import uuid
from sqlalchemy import Column, String, Boolean, DateTime, Text, Integer, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    phone_number = Column(String(20), unique=True)
    kyc_level = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    business_name = Column(String, nullable=True)
    api_key = Column(String, unique=True, index=True, nullable=True)
    is_admin = Column(Boolean, default=False)
    
    # Virtual Account and KYC Fields
    bvn = Column(String(11), nullable=True)
    paystack_customer_code = Column(String, unique=True, nullable=True)
    virtual_account_number = Column(String(50), unique=True, nullable=True)
    virtual_account_bank = Column(String(100), nullable=True)
    virtual_account_name = Column(String(255), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    refresh_tokens = relationship("RefreshToken", back_populates="user")
    customers = relationship("Customer", back_populates="user")
    invoices = relationship("Invoice", back_populates="user")
    # payments = relationship("Payment", back_populates="user") # Payment model does not exist yet
    payouts = relationship("Payout", back_populates="user")
