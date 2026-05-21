"""CLEARPATH CDP — Application Configuration using Pydantic Settings."""
from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ── Application ────────────────────────────────────────────────────────────
    APP_NAME: str = "CLEARPATH CDP"
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True

    # ── Database ───────────────────────────────────────────────────────────────
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "clearpath_cdp"
    POSTGRES_USER: str = "cdp_user"
    POSTGRES_PASSWORD: str = "change_me_strong_password"
    DATABASE_URL: str = ""

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def build_database_url(cls, v: str, info) -> str:
        if v:
            return v
        data = info.data
        return (
            f"postgresql+asyncpg://{data.get('POSTGRES_USER')}:"
            f"{data.get('POSTGRES_PASSWORD')}@{data.get('POSTGRES_HOST')}:"
            f"{data.get('POSTGRES_PORT')}/{data.get('POSTGRES_DB')}"
        )

    # ── Redis ──────────────────────────────────────────────────────────────────
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_URL: str = "redis://redis:6379/0"
    CELERY_BROKER_URL: str = "redis://redis:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/2"
    TOKEN_BLACKLIST_DB: str = "redis://redis:6379/3"

    # ── JWT RS256 ──────────────────────────────────────────────────────────────
    JWT_PRIVATE_KEY_PATH: str = "/app/keys/private.pem"
    JWT_PUBLIC_KEY_PATH: str = "/app/keys/public.pem"
    JWT_ALGORITHM: str = "RS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── CEISA Simulator ────────────────────────────────────────────────────────
    CEISA_SIM_BASE_URL: str = "http://ceisa_sim:8001"
    CEISA_SIM_CLIENT_ID: str = "clearpath_cdp_dev"
    CEISA_SIM_CLIENT_SECRET: str = "change_me_ceisa_secret"
    CEISA_OAUTH_TOKEN_URL: str = "http://ceisa_sim:8001/oauth/token"

    # ── OCR ───────────────────────────────────────────────────────────────────
    TESSDATA_PREFIX: str = "/usr/share/tesseract-ocr/5/tessdata"
    OCR_LANGUAGE: str = "eng+ind"
    OCR_DPI: int = 300
    OCR_CONFIDENCE_THRESHOLD: float = 0.65

    # ── File Upload ────────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "/app/uploads"
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_MIME_TYPES: str = "application/pdf,image/jpeg,image/png,image/tiff"

    # ── CDP Defaults ───────────────────────────────────────────────────────────
    CDP_KODE_KANTOR: str = "050300"
    CDP_KODE_PORT: str = "IDJBK"
    CDP_KOTA_TTD: str = "Cikarang"
    CDP_NAMA_PERUSAHAAN: str = "PT Cikarang Inland Port"

    # ── PgAdmin ────────────────────────────────────────────────────────────────
    PGADMIN_DEFAULT_EMAIL: str = "admin@clearpath-cdp.co.id"
    PGADMIN_DEFAULT_PASSWORD: str = "change_me"

    # ── Flower ────────────────────────────────────────────────────────────────
    FLOWER_BASIC_AUTH: str = "admin:change_me"

    # ── CORS ──────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost,https://localhost"

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse ALLOWED_ORIGINS into a list."""
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    @property
    def allowed_mime_types_list(self) -> List[str]:
        """Parse ALLOWED_MIME_TYPES into a list."""
        return [m.strip() for m in self.ALLOWED_MIME_TYPES.split(",")]

    @property
    def max_upload_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()


settings: Settings = get_settings()
