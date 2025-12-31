from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.db import get_db, SessionLocal
from app.core.redis_client import get_redis
from app.repositories.proposal_repo import ProposalRepository
from app.repositories.donor_repo import DonorRepository
from app.repositories.document_repo import DocumentRepository
from app.repositories.analysis_repo import AnalysisRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.proposal import ProposalGenerateRequest, ProposalOut
from app.schemas.common import Message
from app.services.llm_service import LLMService
from app.services.donor_search_service import DonorSearchService
from app.services.proposal_engine import ProposalEngine


router = APIRouter()


async def _run_proposal_job(job_id: str, user_id: uuid.UUID, ngo_id: uuid.UUID, donor_id: uuid.UUID, document_id: uuid.UUID, proposal_id: uuid.UUID, guidance: str | None) -> None:
    redis = get_redis()
    await redis.hset(f"job:{job_id}", mapping={"status": "running"})
    llm = LLMService()
    engine = ProposalEngine(llm)
    search = DonorSearchService(llm)

    async with SessionLocal() as db:
        try:
            donor = await DonorRepository(db).get(donor_id)
            doc = await DocumentRepository(db).get(document_id)
            proposal = await ProposalRepository(db).get(proposal_id)

            if not donor or not doc or not proposal or doc.ngo_id != ngo_id:
                await redis.hset(f"job:{job_id}", mapping={"status": "failed", "error": "Invalid donor/document/proposal"})
                return

            # Analysis reuse if available
            analysis = await AnalysisRepository(db).get(ngo_id, donor_id)
            if analysis:
                ngo_summary = analysis.parsed_document
                gap = analysis.gap_analysis
            else:
                ngo_parsed = await engine.parse_ngo_document(doc.text_content)
                snippets = await search.get_snippets_for_donor(donor.name)
                donor_reqs = await engine.extract_donor_requirements(donor_name=donor.name, donor_sector=donor.sector, snippets=snippets)
                gap_model = await engine.gap_analysis(ngo_summary=ngo_parsed, donor_requirements=donor_reqs)
                recs = await engine.recommendations(gap_analysis=gap_model)

                await AnalysisRepository(db).upsert(
                    ngo_id=ngo_id,
                    donor_id=donor_id,
                    parsed_document=ngo_parsed.model_dump(),
                    extracted_requirements=donor_reqs.model_dump(),
                    gap_analysis=gap_model.model_dump(),
                    recommendations=recs.model_dump(),
                    pipeline_version=engine.pipeline_version,
                )
                ngo_summary = ngo_parsed.model_dump()
                gap = gap_model.model_dump()

            # Draft letter
            from app.schemas.donor import ParsedNGODocument, GapAnalysis
            ngo_model = ParsedNGODocument.model_validate(ngo_summary)
            gap_model2 = GapAnalysis.model_validate(gap)

            letter = await engine.draft_proposal(
                ngo_summary=ngo_model,
                donor_name=donor.name,
                donor_sector=donor.sector,
                gap_analysis=gap_model2,
                guidance=guidance,
            )

            proposal.content = letter
            proposal.status = "draft"

            await AuditLogRepository(db).log(
                action="proposal_generated",
                user_id=user_id,
                ngo_id=ngo_id,
                details={"proposal_id": str(proposal.id), "donor_id": str(donor_id)},
            )

            await db.commit()
            await redis.hset(f"job:{job_id}", mapping={"status": "done", "proposal_id": str(proposal.id)})

        except Exception:
            await db.rollback()
            await redis.hset(f"job:{job_id}", mapping={"status": "failed", "error": "Proposal generation failed"})


@router.post("/proposals/generate", status_code=status.HTTP_202_ACCEPTED)
async def generate_proposal(
    payload: ProposalGenerateRequest,
    background: BackgroundTasks,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")

    # Create proposal stub so the UI has a stable ID to poll.
    proposal = await ProposalRepository(db).create(
        ngo_id=user.ngo_id,
        donor_id=payload.donor_id,
        content="Generating proposal...",
        status="generating",
    )

    await AuditLogRepository(db).log(
        action="proposal_generate_requested",
        user_id=user.id,
        ngo_id=user.ngo_id,
        details={"proposal_id": str(proposal.id), "donor_id": str(payload.donor_id), "document_id": str(payload.document_id)},
    )

    await db.commit()

    job_id = str(uuid.uuid4())
    redis = get_redis()
    await redis.hset(f"job:{job_id}", mapping={"status": "pending"})
    await redis.expire(f"job:{job_id}", 60 * 30)

    background.add_task(
        _run_proposal_job,
        job_id,
        user.id,
        user.ngo_id,
        payload.donor_id,
        payload.document_id,
        proposal.id,
        payload.guidance,
    )

    return {"job_id": job_id, "proposal_id": str(proposal.id), "status": "pending"}


@router.get("/proposals/jobs/{job_id}")
async def get_proposal_job(job_id: str, user=Depends(get_current_user)) -> dict:
    redis = get_redis()
    data = await redis.hgetall(f"job:{job_id}")
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return data


@router.get("/proposals", response_model=list[ProposalOut])
async def list_proposals(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> list[ProposalOut]:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    items = await ProposalRepository(db).list_for_ngo(user.ngo_id)
    return [ProposalOut.model_validate(p) for p in items]


@router.get("/proposals/{proposal_id}", response_model=ProposalOut)
async def get_proposal(proposal_id: uuid.UUID, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> ProposalOut:
    proposal = await ProposalRepository(db).get(proposal_id)
    if not proposal or proposal.ngo_id != user.ngo_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proposal not found")
    return ProposalOut.model_validate(proposal)
