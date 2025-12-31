from __future__ import annotations

import uuid

from sqlalchemy import String, Text, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.common import UUIDPrimaryKeyMixin, TimestampMixin


class Document(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "documents"

    ngo_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ngos.id", ondelete="CASCADE"), nullable=False, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)

    # Extracted plain text, used for LLM operations and auditing.
    text_content: Mapped[str] = mapped_column(Text, nullable=False)

    ngo = relationship("NGO", back_populates="documents")

    __table_args__ = (
        Index("ix_documents_ngo_created", "ngo_id", "created_at"),
    )
