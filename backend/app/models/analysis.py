from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, JSON, String, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.common import UUIDPrimaryKeyMixin, TimestampMixin


class DonorAnalysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "donor_analyses"

    ngo_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ngos.id", ondelete="CASCADE"), nullable=False, index=True)
    donor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("donors.id", ondelete="CASCADE"), nullable=False, index=True)

    parsed_document: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    extracted_requirements: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    gap_analysis: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    recommendations: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    pipeline_version: Mapped[str] = mapped_column(String(50), default="v1", nullable=False)

    __table_args__ = (
        Index("ix_donor_analyses_ngo_donor", "ngo_id", "donor_id", unique=True),
    )
