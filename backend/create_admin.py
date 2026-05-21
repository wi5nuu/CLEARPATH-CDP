import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_maker
from app.models.user import User
from app.core.security import PasswordHasher
import uuid

async def create_superuser():
    async with async_session_maker() as session:
        # Check if admin already exists
        # To avoid complexity in selecting, let's just use try-except or check
        try:
            admin_email = "admin@clearpath.com"
            hashed = PasswordHasher.hash("admin123")
            
            new_user = User(
                id=uuid.uuid4(),
                email=admin_email,
                full_name="System Administrator",
                hashed_password=hashed,
                role="ADMIN",
                company_name="PT Cikarang Inland Port",
                is_active=True
            )
            session.add(new_user)
            await session.commit()
            print(f"✅ Admin user created successfully!\nEmail: {admin_email}\nPassword: admin123")
        except Exception as e:
            print("⚠️ User already exists or an error occurred:", e)

if __name__ == "__main__":
    asyncio.run(create_superuser())
