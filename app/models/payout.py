import uuid
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey, func, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base

class Payout(Base):
    __tablename__ = "payouts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    reference = Column(String, unique=True, index=True, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String, default="NGN")
    recipient_bank_code = Column(String, nullable=False)
    recipient_account_number = Column(String, nullable=False)
    recipient_name = Column(String, nullable=False)
    recipient_email = Column(String)
    narration = Column(String)
    status = Column(String, default="pending")  # pending, processing, success, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="payouts")
