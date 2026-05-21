"""CLEARPATH CDP — User Repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import PasswordHasher
from app.models.user import User
from app.repositories.base_repository import BaseRepository
from app.schemas.user import UserCreate, UserUpdate


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """User repository with custom email lookup and password hashing."""

    async def get_by_email(self, db: AsyncSession, *, email: str) -> User | None:
        """Find a user by email address."""
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalars().first()

    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        """Create a new user with hashed password."""
        db_obj = User(
            email=obj_in.email,
            full_name=obj_in.full_name,
            hashed_password=PasswordHasher.hash(obj_in.password),
            role=obj_in.role,
            company_name=obj_in.company_name,
            npwp=obj_in.npwp,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


user_repo = UserRepository(User)
