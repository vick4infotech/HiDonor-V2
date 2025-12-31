from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole


class UserRepository:
    """Data access for users."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email.lower())
        return (await self.db.execute(stmt)).scalars().first()

    async def get(self, user_id: uuid.UUID) -> User | None:
        return await self.db.get(User, user_id)

    async def create(self, email: str, password_hash: str, role: UserRole = UserRole.member) -> User:
        user = User(email=email.lower(), password_hash=password_hash, role=role)
        self.db.add(user)
        await self.db.flush()
        return user

    async def set_ngo(self, user: User, ngo_id: uuid.UUID) -> User:
        user.ngo_id = ngo_id
        await self.db.flush()
        return user
