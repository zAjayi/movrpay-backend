from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    phone_number: Optional[str] = None
    bvn: Optional[str] = None
    business_name: Optional[str] = None

class UserCreate(UserBase):
    password: str
    bvn: str # required for virtual account creation

class UserResponse(UserBase):
    id: UUID
    kyc_level: int
    is_active: bool
    is_admin: bool
    paystack_customer_code: Optional[str] = None
    virtual_account_number: Optional[str] = None
    virtual_account_bank: Optional[str] = None
    virtual_account_name: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
