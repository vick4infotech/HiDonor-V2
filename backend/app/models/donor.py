from __future__ import annotations

from sqlalchemy import String, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.common import UUIDPrimaryKeyMixin, TimestampMixin


class Donor(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "donors"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sector: Mapped[str | None] = mapped_column(String(200), nullable=True, index=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # NOTE:
    # "metadata" is a reserved attribute name in SQLAlchemy's Declarative API
    # (Base.metadata is used for the MetaData registry). Using it as a mapped
    # attribute causes an InvalidRequestError at import time.
    #
    # We keep the *database column name* as "metadata" for clarity, but rename
    # the Python attribute to avoid the reserved name.
    donor_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict, nullable=False)

    proposals = relationship("Proposal", back_populates="donor")

    __table_args__ = (
        UniqueConstraint("name", "website", name="uq_donor_name_website"),
    )
