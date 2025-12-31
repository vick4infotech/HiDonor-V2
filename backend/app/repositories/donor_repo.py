from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.donor import Donor


class DonorRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def upsert(self, name: str, sector: str | None, website: str | None, metadata: dict) -> Donor:
        # Simple upsert-by-query to avoid dialect-specific ON CONFLICT.
        stmt = select(Donor).where(Donor.name == name).where(Donor.website == website)
        existing = (await self.db.execute(stmt)).scalars().first()
        if existing:
            existing.sector = sector
            existing.donor_metadata = metadata or existing.donor_metadata
            await self.db.flush()
            return existing

        donor = Donor(name=name, sector=sector, website=website, donor_metadata=metadata or {})
        self.db.add(donor)
        await self.db.flush()
        return donor

    async def get(self, donor_id: uuid.UUID) -> Donor | None:
        return await self.db.get(Donor, donor_id)

    async def list(self, sector: str | None = None, limit: int = 50) -> list[Donor]:
        stmt = select(Donor).order_by(Donor.created_at.desc()).limit(limit)
        if sector:
            stmt = stmt.where(Donor.sector == sector)
        return list((await self.db.execute(stmt)).scalars().all())
