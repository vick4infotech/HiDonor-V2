from __future__ import annotations

import uuid
from pydantic import BaseModel, Field


class NGOOut(BaseModel):
    id: uuid.UUID
    name: str
    sector: str | None
    description: str | None

    model_config = {"from_attributes": True}


class DocumentOut(BaseModel):
    id: uuid.UUID
    filename: str
    content_type: str
    created_at: str

    model_config = {"from_attributes": True}


class DocumentPasteRequest(BaseModel):
    filename: str = Field(default="pasted.txt", max_length=255)
    text: str = Field(min_length=20, max_length=200_000)
