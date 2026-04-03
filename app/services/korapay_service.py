import httpx
import uuid
import logging
from app.config import settings

logger = logging.getLogger(__name__)

class KorapayService:
    def __init__(self):
        self.base_url = settings.KORA_BASE_URL
        self.secret_key = settings.KORA_SECRET_KEY
        self.headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json"
        }

    async def initiate_remittance_payout(self, amount: float, currency: str, bank_code: str, account_number: str, customer_name: str, customer_email: str, narration: str):
        url = f"{self.base_url}/merchant/api/v1/transactions/disburse/remittance"
        reference = f"movr-payout-{uuid.uuid4().hex[:12]}"
        
        payload = {
            "reference": reference,
            "destination": {
                "type": "bank_account",
                "amount": amount,
                "currency": currency,
                "narration": narration,
                "bank_account": {
                    "bank": bank_code,
                    "account": account_number
                },
                "customer": {
                    "name": customer_name,
                    "email": customer_email
                }
            },
            "remittance_data": {
                "sender_name": "MovrPay Payroll System",
                "remittance_purpose": "Payroll / Salary",
                "sender_country_iso": "NG"
            }
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=self.headers)
                response.raise_for_status()
                response_data = response.json()
                
                if response_data.get("status"):
                    return {"success": True, "data": response_data.get("data"), "reference": reference}
                else:
                    return {"success": False, "error": response_data.get("message")}
            except httpx.HTTPError as e:
                logger.error(f"Korapay API error: {str(e)}")
                return {"success": False, "error": str(e)}

    async def verify_payout(self, reference: str):
        url = f"{self.base_url}/merchant/api/v1/transactions/{reference}"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"Korapay API error verifying payout: {str(e)}")
                return {"status": False, "message": str(e)}

kora_service = KorapayService()
