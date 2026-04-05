from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.db.session import get_db
from app.utils.security import get_current_user
from app.schemas.invoice_schema import InvoiceCreate, InvoiceResponse
from app.repositories.invoice_repository import InvoiceRepository

router = APIRouter(prefix="/invoices", tags=["Invoices"])

@router.post("/", response_model=InvoiceResponse)
def create_invoice(
    data: InvoiceCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    repository = InvoiceRepository(db)
    invoice = repository.create_invoice(business_id=current_user.id, data=data)
    return invoice

@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(
    invoice_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    repository = InvoiceRepository(db)
    invoice = repository.get_invoice_by_id(str(invoice_id))
    if not invoice or invoice.business_id != current_user.id:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@router.get("/", response_model=List[InvoiceResponse])
def get_invoices(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    repository = InvoiceRepository(db)
    invoices = repository.get_invoices_by_business(str(current_user.id), skip=skip, limit=limit)
    return invoices

