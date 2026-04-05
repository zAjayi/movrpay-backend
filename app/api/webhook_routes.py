from fastapi import APIRouter, Request, BackgroundTasks, Header, HTTPException
import json
import hashlib
import hmac
from app.config import settings

router = APIRouter()

@router.post("/paystack")
async def receive_webhook(request: Request, x_paystack_signature: str = Header(None)):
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
        pass
    elif event == 'transfer.failed':
        # Handle failed payout
        pass

    return {"status": "success"}
