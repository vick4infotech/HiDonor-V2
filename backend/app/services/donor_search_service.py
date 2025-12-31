from __future__ import annotations

import httpx
from app.services.llm_service import LLMService
from app.services import prompts
from app.schemas.donor import DonorOut
from pydantic import BaseModel, Field


class _RankedDonor(BaseModel):
    name: str
    website: str | None = None
    sector: str | None = None
    rationale: str


class _DonorRankingResponse(BaseModel):
    donors: list[_RankedDonor] = Field(default_factory=list)


class DonorSearchService:
    """Web-search + LLM reasoning donor discovery.

    We intentionally use a keyless public endpoint (DuckDuckGo Instant Answer API)
    for local runs. In production you would likely swap this for a paid SERP provider.
    """

    def __init__(self, llm: LLMService):
        self.llm = llm

    async def _ddg_search(self, query: str) -> str:
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
        async with httpx.AsyncClient(timeout=20.0) as client:
            r = await client.get(url, params=params)
            r.raise_for_status()
            data = r.json()

        # Build a compact snippet string for the LLM.
        parts: list[str] = []
        if data.get("AbstractText"):
            parts.append(data["AbstractText"])
        for t in data.get("RelatedTopics", [])[:10]:
            if isinstance(t, dict):
                if t.get("Text"):
                    parts.append(t["Text"])
                if t.get("FirstURL"):
                    parts.append(f"URL: {t['FirstURL']}")
                for tt in t.get("Topics", [])[:3]:
                    if tt.get("Text"):
                        parts.append(tt["Text"])
                    if tt.get("FirstURL"):
                        parts.append(f"URL: {tt['FirstURL']}")
        return "\n".join(parts)


    async def get_snippets_for_donor(self, donor_name: str) -> str:
        """Fetch compact public snippets about a specific donor's application requirements."""
        query = f"{donor_name} grant application requirements"
        try:
            return await self._ddg_search(query)
        except Exception:
            return "No snippets available."

    async def discover(self, *, sectors: list[str], donor_names: list[str], max_results: int) -> list[_RankedDonor]:
        queries: list[str] = []
        for s in sectors[:10]:
            queries.append(f"top donors for {s} grants")
        for n in donor_names[:10]:
            queries.append(f"{n} funding requirements grant")

        snippets: list[str] = []
        for q in queries[:6]:
            try:
                snippets.append(f"QUERY: {q}\n{await self._ddg_search(q)}")
            except Exception:
                # Ignore individual search failures; continue with what we have.
                continue

        all_snippets = "\n\n".join(snippets) if snippets else "No snippets available."

        ranked = await self.llm.call_json(
            model="openai/gpt-4o-mini",  # fast and cost-effective for extraction
            prompt=prompts.DONOR_RANKING_PROMPT,
            schema_model=_DonorRankingResponse,
            schema_description=prompts.DONOR_RANKING_PROMPT["schema_description"],
            max_results=max_results,
            sectors=", ".join(sectors) if sectors else "None",
            donor_names=", ".join(donor_names) if donor_names else "None",
            snippets=all_snippets,
        )
        # Return at most max_results.
        return ranked.donors[:max_results]
