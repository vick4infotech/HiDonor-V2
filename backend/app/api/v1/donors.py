from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.db import get_db, SessionLocal
from app.core.redis_client import get_redis
from app.repositories.donor_repo import DonorRepository
from app.repositories.document_repo import DocumentRepository
from app.repositories.analysis_repo import AnalysisRepository
from app.schemas.donor import DonorOut, DonorDiscoveryRequest, DonorAnalysisOut
from app.services.llm_service import LLMService
from app.services.donor_search_service import DonorSearchService
from app.services.proposal_engine import ProposalEngine


router = APIRouter()


@router.post("/donors/discover", response_model=list[DonorOut])
async def discover_donors(payload: DonorDiscoveryRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> list[DonorOut]:
    llm = LLMService()
    search = DonorSearchService(llm)
    ranked = await search.discover(sectors=payload.sectors, donor_names=payload.donor_names, max_results=payload.max_results)

    repo = DonorRepository(db)
    donors: list[DonorOut] = []
    for d in ranked:
        donor = await repo.upsert(name=d.name, sector=d.sector, website=d.website, metadata={"rationale": d.rationale})
        donors.append(DonorOut.model_validate(donor))

    await db.commit()
    return donors


@router.get("/donors", response_model=list[DonorOut])
async def list_donors(sector: str | None = None, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> list[DonorOut]:
    donors = await DonorRepository(db).list(sector=sector)
    return [DonorOut.model_validate(d) for d in donors]


async def _run_analysis_job(job_id: str, ngo_id: uuid.UUID, donor_id: uuid.UUID, document_id: uuid.UUID) -> None:
    """Background task: run LLM pipeline and store results."""
    redis = get_redis()
    await redis.hset(f"job:{job_id}", mapping={"status": "running"})
    llm = LLMService()
    engine = ProposalEngine(llm)
    search = DonorSearchService(llm)

    async with SessionLocal() as db:
        donor = await DonorRepository(db).get(donor_id)
        doc = await DocumentRepository(db).get(document_id)
        if not donor or not doc or doc.ngo_id != ngo_id:
            await redis.hset(f"job:{job_id}", mapping={"status": "failed", "error": "Invalid donor or document"})
            return

        try:
            ngo_summary = await engine.parse_ngo_document(doc.text_content)
            snippets = await search.get_snippets_for_donor(donor.name)
            donor_reqs = await engine.extract_donor_requirements(donor_name=donor.name, donor_sector=donor.sector, snippets=snippets)
            gap = await engine.gap_analysis(ngo_summary=ngo_summary, donor_requirements=donor_reqs)
            recs = await engine.recommendations(gap_analysis=gap)

            record = await AnalysisRepository(db).upsert(
                ngo_id=ngo_id,
                donor_id=donor_id,
                parsed_document=ngo_summary.model_dump(),
                extracted_requirements=donor_reqs.model_dump(),
                gap_analysis=gap.model_dump(),
                recommendations=recs.model_dump(),
                pipeline_version=engine.pipeline_version,
            )
            await db.commit()
            await redis.hset(f"job:{job_id}", mapping={"status": "done", "analysis_id": str(record.id)})

        except Exception as e:
            await db.rollback()
            await redis.hset(f"job:{job_id}", mapping={"status": "failed", "error": "Analysis failed"})


@router.post("/donors/{donor_id}/analysis/start")
async def start_analysis(
    donor_id: uuid.UUID,
    document_id: uuid.UUID,
    background: BackgroundTasks,
    user=Depends(get_current_user),
) -> dict:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    job_id = str(uuid.uuid4())
    redis = get_redis()
    await redis.hset(f"job:{job_id}", mapping={"status": "pending"})
    await redis.expire(f"job:{job_id}", 60 * 30)  # 30 minutes

    background.add_task(_run_analysis_job, job_id, user.ngo_id, donor_id, document_id)
    return {"job_id": job_id, "status": "pending"}


@router.get("/donors/analysis/jobs/{job_id}")
async def get_analysis_job(job_id: str, user=Depends(get_current_user)) -> dict:
    redis = get_redis()
    data = await redis.hgetall(f"job:{job_id}")
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return data


@router.get("/donors/{donor_id}/analysis", response_model=DonorAnalysisOut)
async def get_analysis(donor_id: uuid.UUID, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> DonorAnalysisOut:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    record = await AnalysisRepository(db).get(user.ngo_id, donor_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No analysis found")
    return DonorAnalysisOut.model_validate(record)
