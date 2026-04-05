from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Dict

class AuditLogResponse(BaseModel):
    id: int
    actor_id: Optional[UUID] = None
    action: str
    entity_name: str
    entity_id: UUID
    old_values: Optional[Dict] = None
    new_values: Optional[Dict] = None
    created_at: datetime

    class Config:
        from_attributes = True

class AuditLogCreate(BaseModel):
    actor_id: Optional[UUID] = None
    action: str
    entity_name: str
    entity_id: UUID
    old_values: Optional[Dict] = None
    new_values: Optional[Dict] = None
