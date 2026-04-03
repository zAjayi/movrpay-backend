from pydantic import BaseModel, EmailStr, confloat, UUID4
from typing import Optional
from datetime import datetime

class PayoutCreate(BaseModel):
    amount: confloat(gt=0)
    currency: str = "NGN"
    recipient_bank_code: str
    recipient_account_number: str
    recipient_name: str
    recipient_email: EmailStr
    narration: Optional[str] = "Payroll processing"

class PayoutResponse(BaseModel):
    id: UUID4
    reference: str
    amount: float
    currency: str
    status: str
    recipient_name: str
    recipient_account_number: str
    created_at: datetime

    class Config:
        from_attributes = True
