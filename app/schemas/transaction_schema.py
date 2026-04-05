from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Dict
from decimal import Decimal

class CurrencyResponse(BaseModel):
    code: str
    name: str
    symbol: str

    class Config:
        from_attributes = True

class WalletResponse(BaseModel):
    id: UUID
    user_id: UUID
    currency_code: str
    balance: Decimal
    locked_balance: Decimal
    created_at: datetime
    currency: Optional[CurrencyResponse] = None

    class Config:
        from_attributes = True

class TransactionResponse(BaseModel):
    id: UUID
    wallet_id: UUID
    amount: Decimal
    type: str # P2P, PAYROLL, INVOICE, FUNDING
    status: str # PENDING, SUCCESS, FAILED
    idempotency_key: Optional[str] = None
    metadata_: Optional[Dict] = Field(None, alias="metadata")
    created_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True
