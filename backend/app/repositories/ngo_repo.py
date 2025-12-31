from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ngo import NGO


class NGORepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, name: str, sector: str | None, description: str | None) -> NGO:
        ngo = NGO(name=name, sector=sector, description=description)
        self.db.add(ngo)
        await self.db.flush()
        return ngo

    async def get(self, ngo_id: uuid.UUID) -> NGO | None:
        return await self.db.get(NGO, ngo_id)

    async def list(self, limit: int = 50) -> list[NGO]:
        stmt = select(NGO).limit(limit).order_by(NGO.created_at.desc())
        return list((await self.db.execute(stmt)).scalars().all())
