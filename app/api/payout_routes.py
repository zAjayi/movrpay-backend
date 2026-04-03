from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from app.schemas.payout_schema import PayoutCreate, PayoutResponse
from app.services.korapay_service import kora_service
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.payout import Payout
from sqlalchemy import select
# Note: Auth dependency will be added later for current_user
# from app.api.dependencies import get_current_user

router = APIRouter()

@router.post("/", response_model=PayoutResponse)
async def create_payout(
    payout_in: PayoutCreate,
    db: AsyncSession = Depends(get_db),
    # current_user: User = Depends(get_current_user)
):
    # Call Korapay to initiate payout
    kora_response = await kora_service.initiate_remittance_payout(
        amount=payout_in.amount,
        currency=payout_in.currency,
        bank_code=payout_in.recipient_bank_code,
        account_number=payout_in.recipient_account_number,
        customer_name=payout_in.recipient_name,
        customer_email=payout_in.recipient_email,
        narration=payout_in.narration
    )

    if not kora_response.get("success"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payout initialization failed: {kora_response.get('error')}"
        )

    # Note: User association hardcoded temporarily until auth is active
    # For actual integration: user_id = current_user.id
    
    new_payout = Payout(
        user_id="e58ed763-928c-4155-bee9-fdbaaadc15f3", # Dummy ID to avoid breaking
        reference=kora_response["reference"],
        amount=payout_in.amount,
        currency=payout_in.currency,
        recipient_bank_code=payout_in.recipient_bank_code,
        recipient_account_number=payout_in.recipient_account_number,
        recipient_name=payout_in.recipient_name,
        recipient_email=payout_in.recipient_email,
        narration=payout_in.narration,
        status="processing"
    )

    db.add(new_payout)
    await db.commit()
    await db.refresh(new_payout)
    
    return new_payout

@router.get("/", response_model=List[PayoutResponse])
async def list_payouts(
    db: AsyncSession = Depends(get_db)
):
    query = select(Payout)
    result = await db.execute(query)
    payouts = result.scalars().all()
    return payouts
