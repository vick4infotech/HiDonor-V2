from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document


class DocumentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, ngo_id: uuid.UUID, filename: str, content_type: str, text_content: str) -> Document:
        doc = Document(ngo_id=ngo_id, filename=filename, content_type=content_type, text_content=text_content)
        self.db.add(doc)
        await self.db.flush()
        return doc

    async def list_for_ngo(self, ngo_id: uuid.UUID, limit: int = 50) -> list[Document]:
        stmt = select(Document).where(Document.ngo_id == ngo_id).order_by(Document.created_at.desc()).limit(limit)
        return list((await self.db.execute(stmt)).scalars().all())

    async def get(self, doc_id: uuid.UUID) -> Document | None:
        return await self.db.get(Document, doc_id)
