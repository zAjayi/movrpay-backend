from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.db.session import get_db
from app.schemas.transaction_schema import TransactionResponse, WalletResponse
from app.repositories.transaction_repository import TransactionRepository
from app.utils.security import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/wallet", response_model=WalletResponse, summary="Get current user wallet")
async def get_my_wallet(
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)):
    
    repo = TransactionRepository(db)
    wallet = await repo.get_wallet_by_user(current_user.id)
    
    if not wallet:
        wallet = await repo.create_wallet(user_id=current_user.id, currency_code='NGN')
        
    return wallet

@router.get("/", response_model=List[TransactionResponse], summary="Get user transactions")
async def get_my_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)):
    
    repo = TransactionRepository(db)
    wallet = await repo.get_wallet_by_user(current_user.id)
    
    if not wallet:
        return []
        
    transactions = await repo.get_transactions_by_wallet(wallet_id=wallet.id, skip=skip, limit=limit)
    return transactions
