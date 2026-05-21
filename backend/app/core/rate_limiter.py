"""CLEARPATH CDP — Redis-backed Rate Limiter using SlowAPI."""
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings


class RateLimiter:
    """Wrapper around SlowAPI limiter with Redis storage backend."""

    _limiter: Limiter | None = None

    @classmethod
    def get_limiter(cls) -> Limiter:
        """Return singleton Limiter instance backed by Redis."""
        if cls._limiter is None:
            cls._limiter = Limiter(
                key_func=get_remote_address,
                storage_uri=settings.REDIS_URL,
                default_limits=["100/minute"],
            )
        return cls._limiter
