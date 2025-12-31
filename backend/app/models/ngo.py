from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.common import UUIDPrimaryKeyMixin, TimestampMixin


class NGO(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "ngos"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    sector: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    users = relationship("User", back_populates="ngo")
    documents = relationship("Document", back_populates="ngo", cascade="all, delete-orphan")
    proposals = relationship("Proposal", back_populates="ngo", cascade="all, delete-orphan")
