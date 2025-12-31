from __future__ import annotations

import uuid
from pydantic import BaseModel, Field


class DonorOut(BaseModel):
    id: uuid.UUID
    name: str
    sector: str | None
    website: str | None
    # Pull from ORM attribute "donor_metadata" (renamed to avoid SQLAlchemy's
    # reserved "metadata" attribute), but keep API field name as "metadata".
    metadata: dict = Field(default_factory=dict, validation_alias="donor_metadata")

    model_config = {"from_attributes": True}


class DonorDiscoveryRequest(BaseModel):
    sectors: list[str] = Field(default_factory=list, max_length=20)
    donor_names: list[str] = Field(default_factory=list, max_length=20)
    max_results: int = Field(default=8, ge=1, le=20)


class ParsedNGODocument(BaseModel):
    mission: str | None = None
    programs: list[str] = Field(default_factory=list)
    geography: list[str] = Field(default_factory=list)
    budget_range: str | None = None
    compliance: list[str] = Field(default_factory=list)


class DonorRequirements(BaseModel):
    donor_name: str
    requirements: list[str] = Field(default_factory=list)


class GapRequirement(BaseModel):
    name: str
    available: bool
    recommendation: str


class GapAnalysis(BaseModel):
    requirements: list[GapRequirement] = Field(default_factory=list)


class Recommendations(BaseModel):
    bullets: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)


class DonorAnalysisOut(BaseModel):
    ngo_id: uuid.UUID
    donor_id: uuid.UUID
    pipeline_version: str
    parsed_document: dict
    extracted_requirements: dict
    gap_analysis: dict
    recommendations: dict

    model_config = {"from_attributes": True}
