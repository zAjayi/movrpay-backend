from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from app.schemas.payout_schema import PayoutCreate, PayoutResponse
from app.services.paystack_service import paystack_service
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.payout import Payout
from sqlalchemy import select

router = APIRouter()

@router.post('/', response_model=PayoutResponse)
async def create_payout(
    payout_in: PayoutCreate,
    db: AsyncSession = Depends(get_db),
):
    recipient_response = await paystack_service.create_transfer_recipient(
        name=payout_in.recipient_name,
        account_number=payout_in.recipient_account_number,
        bank_code=payout_in.recipient_bank_code,
        currency=payout_in.currency
    )

    if not recipient_response.get('success'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Recipient creation failed: {recipient_response.get('error')}"
        )

    recipient_code = recipient_response['data']['recipient_code']

    transfer_response = await paystack_service.initiate_transfer(
        amount=payout_in.amount,
        recipient_code=recipient_code,
        narration=payout_in.narration
    )

    if not transfer_response.get('success'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payout transfer failed: {transfer_response.get('error')}"
        )

    new_payout = Payout(
        user_id='e58ed763-928c-4155-bee9-fdbaaadc15f3',
        reference=transfer_response['reference'],
        amount=payout_in.amount,
        currency=payout_in.currency,
        recipient_bank_code=payout_in.recipient_bank_code,
        recipient_account_number=payout_in.recipient_account_number,
        recipient_name=payout_in.recipient_name,
        recipient_email=payout_in.recipient_email,
        narration=payout_in.narration,
        status='processing'
    )

    db.add(new_payout)
    await db.commit()
    await db.refresh(new_payout)

    return new_payout

@router.get('/', response_model=List[PayoutResponse])
async def list_payouts(
    db: AsyncSession = Depends(get_db)
):
    query = select(Payout)
    result = await db.execute(query)
    payouts = result.scalars().all()
    return payouts
