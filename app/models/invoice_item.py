import uuid
from sqlalchemy import Column, String, ForeignKey, Numeric, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base

class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    invoice_id = Column(UUID(as_uuid=True), ForeignKey('invoices.id', ondelete='CASCADE'), nullable=False)
    description = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Numeric(20, 4), nullable=False)
    tax_percentage = Column(Numeric(5, 2), default=0)
    amount = Column(Numeric(20, 4), nullable=False) # Evaluated amount

    # Relationships
    invoice = relationship("Invoice", back_populates="items")
