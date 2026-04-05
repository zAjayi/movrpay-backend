from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from app.models.audit_log import AuditLog
from app.schemas.audit_schema import AuditLogCreate
import json

class AuditLogRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_log(self, data: AuditLogCreate) -> AuditLog:
        db_log = AuditLog(**data.model_dump())
        self.db.add(db_log)
        await self.db.commit()
        await self.db.refresh(db_log)
        return db_log

    async def get_logs_by_actor(self, actor_id: str, skip: int = 0, limit: int = 50):
        result = await self.db.execute(
            select(AuditLog).filter(AuditLog.actor_id == actor_id).order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_logs_by_entity(self, entity_name: str, entity_id: str, skip: int = 0, limit: int = 50):
        result = await self.db.execute(
            select(AuditLog).filter(AuditLog.entity_name == entity_name, AuditLog.entity_id == entity_id).order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_all_logs(self, skip: int = 0, limit: int = 50):
        result = await self.db.execute(
            select(AuditLog).order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)
        )
        return result.scalars().all()
