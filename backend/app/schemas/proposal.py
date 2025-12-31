from __future__ import annotations

import uuid
from pydantic import BaseModel, Field


class ProposalGenerateRequest(BaseModel):
    donor_id: uuid.UUID
    document_id: uuid.UUID
    # Optional short note from the NGO user, e.g. emphasis areas.
    guidance: str | None = Field(default=None, max_length=2000)


class ProposalOut(BaseModel):
    id: uuid.UUID
    donor_id: uuid.UUID | None
    ngo_id: uuid.UUID
    content: str
    status: str
    created_at: str

    model_config = {"from_attributes": True}
