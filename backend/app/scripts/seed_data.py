"""Seed initial data for CLEARPATH CDP."""
import asyncio
import asyncio
from app.core.config import settings
from app.core.database import DatabaseManager
from app.core.security import PasswordHasher
from app.core.logger import configure_logging
from app.models.user import User

async def seed():
    """Seed initial admin user."""
    configure_logging()
    print("Starting seed process...")
    await DatabaseManager.init()
    async_session_factory = DatabaseManager.get_session_factory()
    
    async with async_session_factory() as session:
        try:
            # Check if admin already exists
            from sqlalchemy import select
            result = await session.execute(select(User).where(User.email == settings.PGADMIN_DEFAULT_EMAIL))
            admin = result.scalar_one_or_none()
            
            if admin:
                print("Admin user already exists. Skipping.")
            else:
                print(f"Creating default admin user: {settings.PGADMIN_DEFAULT_EMAIL}")
                hashed_password = PasswordHasher.hash("Admin123!")
                new_admin = User(
                    email=settings.PGADMIN_DEFAULT_EMAIL,
                    full_name="System Administrator",
                    hashed_password=hashed_password,
                    role="ADMIN",
                    company_name="Cikarang Dry Port",
                    is_active=True
                )
                session.add(new_admin)
                await session.commit()
                print("Admin user created successfully.")
        except Exception as e:
            print(f"Seed failed: {e}")
            await session.rollback()
        finally:
            await DatabaseManager.close()
            print("Seed process finished.")

if __name__ == "__main__":
    asyncio.run(seed())
