"""Create an admin user.

Usage:
    python -m scripts.create_admin
"""
import asyncio

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models import User, UserRole

ADMIN_EMAIL = "admin@menukart.com"
ADMIN_PASSWORD = "Admin@123"
ADMIN_NAME = "MenuKart Admin"


async def main():
    async with AsyncSessionLocal() as db:
        existing = (await db.execute(select(User).where(User.email == ADMIN_EMAIL))).scalar_one_or_none()
        if existing:
            existing.role = UserRole.admin
            await db.commit()
            print(f"Updated existing user {ADMIN_EMAIL} to admin role.")
        else:
            user = User(
                name=ADMIN_NAME,
                email=ADMIN_EMAIL,
                password_hash=hash_password(ADMIN_PASSWORD),
                role=UserRole.admin,
                is_verified=True,
            )
            db.add(user)
            await db.commit()
            print(f"Created admin user: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
