from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.proposal import Proposal


class ProposalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, ngo_id: uuid.UUID, donor_id: uuid.UUID | None, content: str, status: str = "draft") -> Proposal:
        proposal = Proposal(ngo_id=ngo_id, donor_id=donor_id, content=content, status=status)
        self.db.add(proposal)
        await self.db.flush()
        return proposal

    async def list_for_ngo(self, ngo_id: uuid.UUID, limit: int = 50) -> list[Proposal]:
        stmt = select(Proposal).where(Proposal.ngo_id == ngo_id).order_by(Proposal.created_at.desc()).limit(limit)
        return list((await self.db.execute(stmt)).scalars().all())

    async def get(self, proposal_id: uuid.UUID) -> Proposal | None:
        return await self.db.get(Proposal, proposal_id)
