"""CLEARPATH CDP — JWT RS256 Security & Password Hashing."""
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import structlog
import bcrypt
from jose import JWTError, jwt

from app.core.config import settings

log = structlog.get_logger(__name__)

class PasswordHasher:
    """Handles bcrypt password hashing and verification."""

    @staticmethod
    def hash(password: str) -> str:
        """Hash a plain-text password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    @staticmethod
    def verify(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain-text password against a bcrypt hash."""
        try:
            return bcrypt.checkpw(
                plain_password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except ValueError:
            return False


# ── In-Memory Token Store (fallback when Redis is unavailable) ─────────────────
class _MemoryTokenStore:
    """Simple in-memory token blacklist/store for local development."""

    def __init__(self):
        self._blacklist: dict[str, float] = {}   # jti -> expire_epoch
        self._refresh: dict[str, str] = {}        # user_id -> jti

    async def setex(self, key: str, ttl: int, value: str) -> None:
        expire = datetime.now(timezone.utc).timestamp() + ttl
        self._blacklist[key] = expire

    async def get(self, key: str) -> str | None:
        expire = self._blacklist.get(key)
        if expire is None:
            return None
        if datetime.now(timezone.utc).timestamp() > expire:
            del self._blacklist[key]
            return None
        return "1"

    async def set_refresh(self, user_id: str, jti: str, ttl: int) -> None:
        self._refresh[user_id] = jti

    async def get_refresh(self, user_id: str) -> str | None:
        return self._refresh.get(user_id)

    async def delete_refresh(self, user_id: str) -> None:
        self._refresh.pop(user_id, None)


def _is_memory_url(url: str) -> bool:
    return url.startswith("memory://") or url == "" or url is None


class JWTManager:
    """Handles RS256 JWT access/refresh token creation and validation."""

    _private_key: str | None = None
    _public_key: str | None = None
    _redis = None               # aioredis.Redis or None
    _memory_store: _MemoryTokenStore | None = None

    @classmethod
    def _load_keys(cls) -> None:
        """Load RSA keypair from filesystem (lazy load)."""
        if cls._private_key is None:
            private_path = Path(settings.JWT_PRIVATE_KEY_PATH)
            public_path = Path(settings.JWT_PUBLIC_KEY_PATH)
            if not private_path.exists():
                raise FileNotFoundError(f"JWT private key not found: {private_path.absolute()}")
            if not public_path.exists():
                raise FileNotFoundError(f"JWT public key not found: {public_path.absolute()}")
            cls._private_key = private_path.read_text()
            cls._public_key = public_path.read_text()

    @classmethod
    def _get_store(cls):
        """Return either Redis client or in-memory store (lazy init)."""
        if _is_memory_url(settings.TOKEN_BLACKLIST_DB):
            if cls._memory_store is None:
                cls._memory_store = _MemoryTokenStore()
                log.warning("token_store_fallback", mode="memory", reason="TOKEN_BLACKLIST_DB is memory://")
            return cls._memory_store, False
        else:
            if cls._redis is None:
                import redis.asyncio as aioredis
                cls._redis = aioredis.from_url(
                    settings.TOKEN_BLACKLIST_DB,
                    encoding="utf-8",
                    decode_responses=True,
                )
            return cls._redis, True

    @classmethod
    def create_access_token(cls, subject: str, extra_claims: dict[str, Any] | None = None) -> str:
        """
        Create a short-lived RS256 JWT access token.

        Args:
            subject: User ID (UUID string) to embed as 'sub'.
            extra_claims: Optional additional claims to include.

        Returns:
            Signed JWT string.
        """
        cls._load_keys()
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = {
            "sub": subject,
            "iat": now,
            "exp": expire,
            "jti": str(uuid.uuid4()),
            "type": "access",
        }
        if extra_claims:
            payload.update(extra_claims)
        return jwt.encode(payload, cls._private_key, algorithm=settings.JWT_ALGORITHM)

    @classmethod
    def create_refresh_token(cls, subject: str) -> tuple[str, str]:
        """
        Create a long-lived refresh token.

        Returns:
            Tuple of (token_string, jti) where jti is used for rotation/revocation.
        """
        cls._load_keys()
        now = datetime.now(timezone.utc)
        expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        jti = str(uuid.uuid4())
        payload = {
            "sub": subject,
            "iat": now,
            "exp": expire,
            "jti": jti,
            "type": "refresh",
        }
        token = jwt.encode(payload, cls._private_key, algorithm=settings.JWT_ALGORITHM)
        return token, jti

    @classmethod
    def decode_token(cls, token: str) -> dict[str, Any]:
        """
        Decode and validate a JWT token.

        Args:
            token: The JWT string.

        Returns:
            Decoded payload dict.

        Raises:
            JWTError: If token is invalid, expired, or tampered.
        """
        cls._load_keys()
        return jwt.decode(token, cls._public_key, algorithms=[settings.JWT_ALGORITHM])

    @classmethod
    async def blacklist_token(cls, jti: str, expire_seconds: int) -> None:
        """Add a token JTI to the blacklist."""
        store, is_redis = cls._get_store()
        await store.setex(f"blacklist:{jti}", expire_seconds, "1")
        log.info("token_blacklisted", jti=jti, ttl=expire_seconds)

    @classmethod
    async def is_blacklisted(cls, jti: str) -> bool:
        """Check if a token JTI is in the blacklist."""
        store, is_redis = cls._get_store()
        result = await store.get(f"blacklist:{jti}")
        return result is not None

    @classmethod
    async def store_refresh_token(cls, user_id: str, jti: str) -> None:
        """Store current refresh token JTI for user (for rotation)."""
        store, is_redis = cls._get_store()
        ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
        if is_redis:
            await store.setex(f"refresh:{user_id}", ttl, jti)
        else:
            await store.set_refresh(user_id, jti, ttl)

    @classmethod
    async def get_stored_refresh_jti(cls, user_id: str) -> str | None:
        """Get stored refresh token JTI for user."""
        store, is_redis = cls._get_store()
        if is_redis:
            return await store.get(f"refresh:{user_id}")
        else:
            return await store.get_refresh(user_id)

    @classmethod
    async def revoke_refresh_token(cls, user_id: str) -> None:
        """Remove stored refresh token JTI for user."""
        store, is_redis = cls._get_store()
        if is_redis:
            await store.delete(f"refresh:{user_id}")
        else:
            await store.delete_refresh(user_id)
