from fastapi import APIRouter, Request, BackgroundTasks, Header, HTTPException, Depends
import json
import hashlib
import hmac
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.db.session import get_db
from app.models.payout import Payout
from app.repositories.transaction_repository import TransactionRepository

router = APIRouter()

@router.post("/paystack")
async def receive_webhook(request: Request, x_paystack_signature: str = Header(None), db: AsyncSession = Depends(get_db)):
    payload = await request.body()
    
    # Validate signature
    secret = settings.PAYSTACK_WEBHOOK_SECRET.encode('utf-8')
    signature = hmac.new(secret, payload, digestmod=hashlib.sha512).hexdigest()
    
    if signature != x_paystack_signature:
        raise HTTPException(status_code=400, detail="Invalid signature")

    data = await request.json()
    event = data.get('event')
    
    if event == 'charge.success':
        # Handle successful wallet funding/invoice payment
        pass
    elif event == 'transfer.success':
        # Handle successful payout
        transfer_data = data.get('data', {})
        reference = transfer_data.get('reference')
        
        query = select(Payout).where(Payout.reference == reference)
        result = await db.execute(query)
        payout = result.scalars().first()
        
        if payout and payout.status != 'success':
            payout.status = 'success'
            db.add(payout)
            await db.commit()
            
    elif event == 'transfer.failed' or event == 'transfer.reversed':
        # Handle failed payout
        transfer_data = data.get('data', {})
        reference = transfer_data.get('reference')
        
        query = select(Payout).where(Payout.reference == reference)
        result = await db.execute(query)
        payout = result.scalars().first()
        
        if payout and payout.status not in ['success', 'failed', 'reversed']:
            payout.status = 'failed'
            
            # Refund user for failed transfer including fees
            # Using same fee calculation logic
            base_fee = 0
            if payout.amount <= 5000:
                base_fee = 10
            elif payout.amount <= 50000:
                base_fee = 25
            else:
                base_fee = 50
            total_deducted = payout.amount + base_fee + 5
            
            repo = TransactionRepository(db)
            wallet = await repo.get_wallet_by_user(payout.user_id)
            if wallet:
                wallet.balance += total_deducted
                db.add(wallet)
                
            db.add(payout)
            await db.commit()

    return {"status": "success"}
