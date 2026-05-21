"""CLEARPATH CDP — Audit Repository."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.repositories.base_repository import BaseRepository


class AuditRepository(BaseRepository[AuditLog, dict, dict]):
    """Audit Log repository for system administrators."""

    async def get_multi_filtered(
        self, 
        db: AsyncSession, 
        *, 
        user_id: uuid.UUID | None = None,
        action: str | None = None,
        skip: int = 0, 
        limit: int = 100
    ) -> list[AuditLog]:
        """Get audit logs with optional filtering."""
        query = select(AuditLog).order_by(AuditLog.created_at.desc())
        
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        if action:
            query = query.filter(AuditLog.action == action)
            
        result = await db.execute(query.offset(skip).limit(limit))
        return list(result.scalars().all())


audit_repo = AuditRepository(AuditLog)
