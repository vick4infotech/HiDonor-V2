from __future__ import annotations

import enum
import uuid

from sqlalchemy import String, Boolean, Enum, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.common import UUIDPrimaryKeyMixin, TimestampMixin


class UserRole(str, enum.Enum):
    admin = "admin"
    member = "member"


class User(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.member, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    ngo_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("ngos.id", ondelete="SET NULL"), nullable=True)
    ngo = relationship("NGO", back_populates="users")

    __table_args__ = (
        Index("ix_users_email_lower", "email"),
    )
