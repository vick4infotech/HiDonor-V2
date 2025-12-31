from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis import DonorAnalysis


class AnalysisRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, ngo_id: uuid.UUID, donor_id: uuid.UUID) -> DonorAnalysis | None:
        stmt = select(DonorAnalysis).where(DonorAnalysis.ngo_id == ngo_id, DonorAnalysis.donor_id == donor_id)
        return (await self.db.execute(stmt)).scalars().first()

    async def upsert(
        self,
        ngo_id: uuid.UUID,
        donor_id: uuid.UUID,
        parsed_document: dict,
        extracted_requirements: dict,
        gap_analysis: dict,
        recommendations: dict,
        pipeline_version: str,
    ) -> DonorAnalysis:
        existing = await self.get(ngo_id, donor_id)
        if existing:
            existing.parsed_document = parsed_document
            existing.extracted_requirements = extracted_requirements
            existing.gap_analysis = gap_analysis
            existing.recommendations = recommendations
            existing.pipeline_version = pipeline_version
            await self.db.flush()
            return existing

        record = DonorAnalysis(
            ngo_id=ngo_id,
            donor_id=donor_id,
            parsed_document=parsed_document,
            extracted_requirements=extracted_requirements,
            gap_analysis=gap_analysis,
            recommendations=recommendations,
            pipeline_version=pipeline_version,
        )
        self.db.add(record)
        await self.db.flush()
        return record
