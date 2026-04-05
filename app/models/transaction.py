import uuid
from sqlalchemy import Column, String, Numeric, DateTime, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base

class Currency(Base):
    __tablename__ = "currencies"

    code = Column(String(3), primary_key=True) # e.g. 'NGN'
    name = Column(String(50), nullable=False)  # e.g. 'Nigerian Naira'
    symbol = Column(String(5), nullable=False) # e.g. '₦'


class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    currency_code = Column(String(3), ForeignKey("currencies.code"), nullable=False)
    balance = Column(Numeric(20, 4), nullable=False, default=0)
    locked_balance = Column(Numeric(20, 4), nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", backref="wallets")
    currency = relationship("Currency")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id"), nullable=False, index=True)
    amount = Column(Numeric(20, 4), nullable=False) # Positive (Credit), Negative (Debit)
    type = Column(String(20), nullable=False) # P2P, PAYROLL, INVOICE, FUNDING
    status = Column(String(20), nullable=False) # PENDING, SUCCESS, FAILED
    idempotency_key = Column(String(255), unique=True, nullable=True) # Prevents duplicates
    metadata_ = Column("metadata", JSONB, nullable=True) # Extra info (IP, Device ID)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    wallet = relationship("Wallet", backref="transactions")

