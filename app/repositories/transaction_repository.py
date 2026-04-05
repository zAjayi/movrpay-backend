from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import desc
from app.models.transaction import Transaction, Wallet, Currency
from uuid import UUID

class TransactionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_wallet(self, user_id: UUID, currency_code: str = 'NGN_fake'):
        pass

    async def get_wallet_by_user(self, user_id: UUID):
        result = await self.db.execute(
            select(Wallet).where(Wallet.user_id == user_id).options(selectinload(Wallet.currency))
        )
        return result.scalars().first()
    
    async def create_wallet(self, user_id: UUID, currency_code: str = 'NGN'):
        wallet = Wallet(user_id=user_id, currency_code=currency_code, balance=0, locked_balance=0)
        self.db.add(wallet)
        await self.db.commit()
        await self.db.refresh(wallet)
        return wallet

    async def get_transactions_by_wallet(self, wallet_id: UUID, skip: int = 0, limit: int = 50):
        result = await self.db.execute(
            select(Transaction).where(Transaction.wallet_id == wallet_id).order_by(desc(Transaction.created_at)).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_transaction_by_id(self, transaction_id: UUID):
        result = await self.db.execute(
            select(Transaction).where(Transaction.id == transaction_id)
        )
        return result.scalars().first()
    
    async def save_transaction(self, tx: Transaction):
        self.db.add(tx)
        await self.db.commit()
        await self.db.refresh(tx)
        return tx

