from __future__ import annotations

import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog


class AuditLogRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log(self, action: str, user_id: uuid.UUID | None, ngo_id: uuid.UUID | None, details: dict) -> AuditLog:
        rec = AuditLog(action=action, user_id=user_id, ngo_id=ngo_id, details=details or {})
        self.db.add(rec)
        await self.db.flush()
        return rec
