from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from app.schemas.payout_schema import PayoutCreate, PayoutResponse
from app.services.paystack_service import paystack_service
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.payout import Payout
from app.models.user import User
from app.utils.security import get_current_user
from app.repositories.transaction_repository import TransactionRepository
from sqlalchemy import select

router = APIRouter()

def calculate_fee(amount: float) -> float:
    # Base fee structure according to Paystack + 5 NGN platform charge
    base_fee = 0
    if amount <= 5000:
        base_fee = 10
    elif amount <= 50000:
        base_fee = 25
    else:
        base_fee = 50
    return base_fee + 5

@router.post('/', response_model=PayoutResponse)
async def create_payout(
    payout_in: PayoutCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = TransactionRepository(db)
    wallet = await repo.get_wallet_by_user(current_user.id)
    
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Wallet not found for the user."
        )

    # Check balance
    fee = calculate_fee(payout_in.amount)
    total_deduction = payout_in.amount + fee
    
    if wallet.balance < total_deduction:
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient wallet balance for this transfer including fees."
        )

    # Deduct balance immediately
    wallet.balance -= total_deduction
    db.add(wallet)
    await db.flush() # Commit deduction before issuing external transfer

    recipient_response = await paystack_service.create_transfer_recipient(
        name=payout_in.recipient_name,
        account_number=payout_in.recipient_account_number,
        bank_code=payout_in.recipient_bank_code,
        currency=payout_in.currency
    )

    if not recipient_response.get('success'):
        # Rollback deduction on failure
        wallet.balance += total_deduction
        db.add(wallet)
        await db.commit()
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
        # Rollback deduction on failure
        wallet.balance += total_deduction
        db.add(wallet)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payout transfer failed: {transfer_response.get('error')}"
        )

    new_payout = Payout(
        user_id=current_user.id,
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
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(Payout).where(Payout.user_id == current_user.id)
    result = await db.execute(query)
    payouts = result.scalars().all()
    return payouts
