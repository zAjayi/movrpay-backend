from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from decimal import Decimal

from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem
from app.schemas.invoice_schema import InvoiceCreate

class InvoiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_invoice(self, business_id: str, data: InvoiceCreate) -> Invoice:
        total_amount = Decimal('0.0000')
        items_to_create = []

        for item_data in data.items:
            # calculate sub total for the item
            item_amount = Decimal(item_data.quantity) * Decimal(item_data.unit_price)
            if item_data.tax_percentage:
                tax = (item_amount * Decimal(item_data.tax_percentage)) / Decimal('100')
                item_amount += tax
            
            total_amount += item_amount
            
            invoice_item = InvoiceItem(
                description=item_data.description,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                tax_percentage=item_data.tax_percentage,
                amount=item_amount
            )
            items_to_create.append(invoice_item)

        invoice_db = Invoice(
            business_id=business_id,
            customer_id=data.customer_id,
            total_amount=total_amount,
            due_date=data.due_date,
            status="DRAFT"
        )
        
        invoice_db.items = items_to_create

        self.db.add(invoice_db)
        self.db.commit()
        self.db.refresh(invoice_db)
        return invoice_db

    def get_invoice_by_id(self, invoice_id: str) -> Optional[Invoice]:
        stmt = select(Invoice).options(selectinload(Invoice.items)).where(Invoice.id == invoice_id)
        result = self.db.execute(stmt)
        return result.scalars().first()

    def get_invoices_by_business(self, business_id: str, skip: int = 0, limit: int = 20) -> List[Invoice]:
        stmt = select(Invoice).options(selectinload(Invoice.items)).where(Invoice.business_id == business_id).offset(skip).limit(limit)
        result = self.db.execute(stmt)
        return result.scalars().all()
