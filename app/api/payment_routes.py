from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from app.services.paystack_service import paystack_service
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()

class FundingRequest(BaseModel):
    email: str
    amount: float
    currency: Optional[str] = "NGN"

class VerifyRequest(BaseModel):
    reference: str

@router.post("/fund")
async def fund_wallet(
    request: FundingRequest,
    db: AsyncSession = Depends(get_db)
):
    response = await paystack_service.initialize_transaction(
        email=request.email,
        amount=request.amount,
        currency=request.currency
    )
    if not response.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response.get("error")
        )
    return {"message": "Transaction initialized", "data": response["data"]}

@router.post("/verify")
async def verify_transaction(
    request: VerifyRequest,
    db: AsyncSession = Depends(get_db)
):
    response = await paystack_service.verify_transaction(request.reference)
    if not response.get("status"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response.get("message")
        )
    
    data = response.get("data", {})
    if data.get("status") == "success":
        # Handle wallet funding logic here
        pass

    return {"message": "Transaction verified", "data": data}
