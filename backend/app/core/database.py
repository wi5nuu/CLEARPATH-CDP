"""CLEARPATH CDP — Async Database Manager using SQLAlchemy 2.0."""
from typing import AsyncGenerator

import structlog
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

log = structlog.get_logger(__name__)


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all ORM models."""
    pass


class DatabaseManager:
    """Singleton manager for async database engine and sessions."""

    _engine: AsyncEngine | None = None
    _session_factory: async_sessionmaker[AsyncSession] | None = None

    @classmethod
    async def init(cls) -> None:
        """Initialize async engine and session factory."""
        cls._engine = create_async_engine(
            settings.DATABASE_URL,
            echo=settings.DEBUG,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            pool_recycle=3600,
        )
        cls._session_factory = async_sessionmaker(
            cls._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
            autocommit=False,
        )
        log.info("Database engine initialized", url=settings.POSTGRES_HOST)

    @classmethod
    async def close(cls) -> None:
        """Dispose engine connection pool."""
        if cls._engine:
            await cls._engine.dispose()
            log.info("Database engine disposed")

    @classmethod
    def get_session_factory(cls) -> async_sessionmaker[AsyncSession]:
        """Return the session factory."""
        if cls._session_factory is None:
            raise RuntimeError("DatabaseManager not initialized. Call init() first.")
        return cls._session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a database session per request."""
    factory = DatabaseManager.get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
