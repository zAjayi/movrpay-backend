from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.db.session import get_db
from app.schemas.audit_schema import AuditLogResponse
from app.repositories.audit_log_repository import AuditLogRepository
from app.utils.security import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/", response_model=List[AuditLogResponse], summary="Get audit logs (Admin only)")
async def get_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)):
    
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    repo = AuditLogRepository(db)
    logs = await repo.get_all_logs(skip=skip, limit=limit)
    return logs

@router.get("/me", response_model=List[AuditLogResponse], summary="Get my audit logs")
async def get_my_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)):
    
    repo = AuditLogRepository(db)
    logs = await repo.get_logs_by_actor(actor_id=current_user.id, skip=skip, limit=limit)
    return logs
