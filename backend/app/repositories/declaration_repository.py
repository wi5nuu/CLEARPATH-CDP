"""CLEARPATH CDP — Declaration Repository."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.declaration import CustomsDeclaration
from app.repositories.base_repository import BaseRepository
from app.schemas.ceisa import CEISAPayload


class DeclarationRepository(BaseRepository[CustomsDeclaration, CEISAPayload, CEISAPayload]):
    """Customs Declaration repository."""

    async def get_multi_by_user(
        self, db: AsyncSession, *, user_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> list[CustomsDeclaration]:
        """Get declarations for a specific user."""
        result = await db.execute(
            select(CustomsDeclaration)
            .filter(CustomsDeclaration.user_id == user_id)
            .order_by(CustomsDeclaration.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_with_responses(self, db: AsyncSession, *, id: uuid.UUID) -> CustomsDeclaration | None:
        """Get a declaration and eagerly load CEISA responses."""
        result = await db.execute(
            select(CustomsDeclaration)
            .options(selectinload(CustomsDeclaration.responses))
            .filter(CustomsDeclaration.id == id)
        )
        return result.scalars().first()
        
    async def get_by_nomor_aju(self, db: AsyncSession, *, nomor_aju: str) -> CustomsDeclaration | None:
        """Get declaration by Nomor AJU."""
        result = await db.execute(
            select(CustomsDeclaration).filter(CustomsDeclaration.nomor_aju == nomor_aju)
        )
        return result.scalars().first()


declaration_repo = DeclarationRepository(CustomsDeclaration)
