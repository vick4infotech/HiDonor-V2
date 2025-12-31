from __future__ import annotations

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.db import get_db
from app.repositories.ngo_repo import NGORepository
from app.repositories.document_repo import DocumentRepository
from app.schemas.ngo import NGOOut, DocumentOut, DocumentPasteRequest
from app.services.document_service import extract_text_from_upload

router = APIRouter()


@router.get("/ngos/me", response_model=NGOOut)
async def get_my_ngo(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> NGOOut:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    ngo = await NGORepository(db).get(user.ngo_id)
    if not ngo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NGO not found")
    return NGOOut.model_validate(ngo)


@router.get("/ngos/documents", response_model=list[DocumentOut])
async def list_documents(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> list[DocumentOut]:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    docs = await DocumentRepository(db).list_for_ngo(user.ngo_id)
    return [DocumentOut.model_validate(d) for d in docs]


@router.post("/ngos/documents/paste", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def paste_document(payload: DocumentPasteRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> DocumentOut:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    doc = await DocumentRepository(db).create(
        ngo_id=user.ngo_id,
        filename=payload.filename,
        content_type="text/plain",
        text_content=payload.text,
    )
    await db.commit()
    return DocumentOut.model_validate(doc)


@router.post("/ngos/documents/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> DocumentOut:
    if not user.ngo_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not linked to an NGO")
    content_type, text_content = await extract_text_from_upload(file)
    doc = await DocumentRepository(db).create(
        ngo_id=user.ngo_id,
        filename=file.filename or "upload",
        content_type=content_type,
        text_content=text_content,
    )
    await db.commit()
    return DocumentOut.model_validate(doc)
