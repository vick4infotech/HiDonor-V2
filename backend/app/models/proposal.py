from __future__ import annotations

import uuid

from sqlalchemy import Text, ForeignKey, String, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.common import UUIDPrimaryKeyMixin, TimestampMixin


class Proposal(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "proposals"

    ngo_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ngos.id", ondelete="CASCADE"), nullable=False, index=True)
    donor_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("donors.id", ondelete="SET NULL"), nullable=True, index=True)

    # Donor-specific proposal letter (controlled free text)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False)

    ngo = relationship("NGO", back_populates="proposals")
    donor = relationship("Donor", back_populates="proposals")

    __table_args__ = (
        Index("ix_proposals_ngo_created", "ngo_id", "created_at"),
    )
