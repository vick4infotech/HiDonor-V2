from __future__ import annotations

import json

from app.services.llm_service import LLMService
from app.services import prompts
from app.schemas.donor import ParsedNGODocument, DonorRequirements, GapAnalysis, Recommendations


class ProposalEngine:
    """Implements the strict, versioned LLM pipeline."""

    def __init__(self, llm: LLMService):
        self.llm = llm
        self.pipeline_version = prompts.PIPELINE_VERSION

    async def parse_ngo_document(self, document_text: str) -> ParsedNGODocument:
        return await self.llm.call_json(
            model="openai/gpt-4o-mini",
            prompt=prompts.PARSE_NGO_DOC_PROMPT,
            schema_model=ParsedNGODocument,
            schema_description=prompts.PARSE_NGO_DOC_PROMPT["schema_description"],
            document=document_text,
        )

    async def extract_donor_requirements(self, *, donor_name: str, donor_sector: str | None, snippets: str) -> DonorRequirements:
        return await self.llm.call_json(
            model="openai/gpt-4o-mini",
            prompt=prompts.EXTRACT_DONOR_REQUIREMENTS_PROMPT,
            schema_model=DonorRequirements,
            schema_description=prompts.EXTRACT_DONOR_REQUIREMENTS_PROMPT["schema_description"],
            donor_name=donor_name,
            donor_sector=donor_sector or "Unknown",
            snippets=snippets,
        )

    async def gap_analysis(self, *, ngo_summary: ParsedNGODocument, donor_requirements: DonorRequirements) -> GapAnalysis:
        return await self.llm.call_json(
            model="openai/gpt-4o-mini",
            prompt=prompts.GAP_ANALYSIS_PROMPT,
            schema_model=GapAnalysis,
            schema_description=prompts.GAP_ANALYSIS_PROMPT["schema_description"],
            ngo_summary=ngo_summary.model_dump(),
            donor_requirements=donor_requirements.model_dump(),
        )

    async def recommendations(self, *, gap_analysis: GapAnalysis) -> Recommendations:
        return await self.llm.call_json(
            model="openai/gpt-4o-mini",
            prompt=prompts.RECOMMENDATIONS_PROMPT,
            schema_model=Recommendations,
            schema_description=prompts.RECOMMENDATIONS_PROMPT["schema_description"],
            gap_analysis=gap_analysis.model_dump(),
        )

    async def draft_proposal(
        self,
        *,
        ngo_summary: ParsedNGODocument,
        donor_name: str,
        donor_sector: str | None,
        gap_analysis: GapAnalysis,
        guidance: str | None,
    ) -> str:
        highlights = []
        for r in gap_analysis.requirements[:6]:
            if not r.available:
                highlights.append(f"Missing: {r.name} → {r.recommendation}")
        text = await self.llm.call_text(
            model="anthropic/claude-3.5-sonnet",
            prompt=prompts.PROPOSAL_DRAFT_PROMPT,
            ngo_summary=json.dumps(ngo_summary.model_dump(), ensure_ascii=False),
            donor_name=donor_name,
            donor_sector=donor_sector or "Unknown",
            gap_highlights="\n".join(highlights) if highlights else "No critical gaps identified.",
            guidance=guidance or "None",
        )
        # Safety clamp: never return unbounded text.
        return text[:12000]
