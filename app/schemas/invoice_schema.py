from pydantic import BaseModel, condecimal
from typing import List, Optional
from datetime import datetime
from uuid import UUID

class InvoiceItemBase(BaseModel):
    description: str
    quantity: int = 1
    unit_price: condecimal(max_digits=20, decimal_places=4)
    tax_percentage: Optional[condecimal(max_digits=5, decimal_places=2)] = 0

class InvoiceItemCreate(InvoiceItemBase):
    pass

class InvoiceItemResponse(InvoiceItemBase):
    id: UUID
    amount: condecimal(max_digits=20, decimal_places=4)

    class Config:
        from_attributes = True

class InvoiceBase(BaseModel):
    customer_id: UUID
    due_date: Optional[datetime] = None

class InvoiceCreate(InvoiceBase):
    items: List[InvoiceItemCreate]

class InvoiceResponse(InvoiceBase):
    id: UUID
    business_id: UUID
    total_amount: condecimal(max_digits=20, decimal_places=4)
    status: str
    created_at: datetime
    items: List[InvoiceItemResponse] = []

    class Config:
        from_attributes = True
