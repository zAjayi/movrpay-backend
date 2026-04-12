import httpx
import uuid
import logging
from app.config import settings

logger = logging.getLogger(__name__)

class PaystackService:
    def __init__(self):
        self.base_url = settings.PAYSTACK_BASE_URL
        self.secret_key = settings.PAYSTACK_SECRET_KEY
        self.headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json"
        }

    async def initialize_transaction(self, email: str, amount: float, currency: str = "NGN", callback_url: str = None):
        """Initializes a Paystack transaction to fund a wallet/pay an invoice. Amount is in Naira (not kobo)."""
        url = f"{self.base_url}/transaction/initialize"
        reference = f"movr-in-{uuid.uuid4().hex[:12]}"
        
        amount_kobo = int(amount * 100)
        
        payload = {
            "email": email,
            "amount": amount_kobo,
            "currency": currency,
            "reference": reference
        }
        if callback_url:
            payload["callback_url"] = callback_url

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
                logger.error(f"Paystack initialize transaction error: {str(e)}")
                return {"success": False, "error": str(e)}

    async def verify_transaction(self, reference: str):
        url = f"{self.base_url}/transaction/verify/{reference}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"Paystack API error verifying transaction: {str(e)}")
                return {"status": False, "message": str(e)}

    async def create_customer(self, email: str, first_name: str, last_name: str, phone: str = None):
        url = f"{self.base_url}/customer"
        payload = {
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "phone": phone
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=self.headers)
                response.raise_for_status()
                response_data = response.json()
                if response_data.get("status"):
                    return {"success": True, "data": response_data.get("data")}
                return {"success": False, "error": response_data.get("message")}
            except httpx.HTTPError as e:
                logger.error(f"Paystack API error creating customer: {str(e)}")
                return {"success": False, "error": str(e)}

    async def validate_customer(self, customer_code: str, bvn: str, first_name: str, last_name: str):
        url = f"{self.base_url}/customer/{customer_code}/identification"
        payload = {
            "country": "NG",
            "type": "bvn",
            "value": bvn,
            "bvn": bvn,
            "account_number": "",
            "bank_code": "",
            "first_name": first_name,
            "last_name": last_name
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=self.headers)
                response_data = response.json()
                if response_data.get("status"):
                    return {"success": True, "data": response_data.get("data")}
                return {"success": False, "error": response_data.get("message")}
            except httpx.HTTPError as e:
                logger.error(f"Paystack API error validating customer: {str(e)}")
                return {"success": False, "error": str(e)}

    async def create_dedicated_account(self, customer_code: str):
        url = f"{self.base_url}/dedicated_account"
        payload = {
            "customer": customer_code,
            "preferred_bank": "wema-bank"
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=self.headers)
                response_data = response.json()
                if response_data.get("status"):
                    return {"success": True, "data": response_data.get("data")}
                return {"success": False, "error": response_data.get("message")}
            except httpx.HTTPError as e:
                logger.error(f"Paystack API error creating dedicated account: {str(e)}")
                return {"success": False, "error": str(e)}

    async def create_transfer_recipient(self, name: str, account_number: str, bank_code: str, currency: str = "NGN"):
        url = f"{self.base_url}/transferrecipient"
        
        payload = {
            "type": "nuban",
            "name": name,
            "account_number": account_number,
            "bank_code": bank_code,
            "currency": currency
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=self.headers)
            except httpx.HTTPError as e:
                logger.error(f"Paystack API connection error: {str(e)}")
                return {"success": False, "error": str(e)}

            response_data = response.json()
            if response.is_success and response_data.get("status"):
                return {"success": True, "data": response_data.get("data")}
            else:
                error_msg = response_data.get("message", "Unknown error")
                logger.error(f"Paystack API error: {error_msg}")
                return {"success": False, "error": error_msg}

    async def initiate_transfer(self, amount: float, recipient_code: str, narration: str = "MovrPay Payout"):
        url = f"{self.base_url}/transfer"
        reference = f"movr-out-{uuid.uuid4().hex[:12]}"
        amount_kobo = int(amount * 100)
        
        payload = {
            "source": "balance",
            "amount": amount_kobo,
            "recipient": recipient_code,
            "reason": narration,
            "reference": reference
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=self.headers)
            except httpx.HTTPError as e:
                logger.error(f"Paystack API connection error: {str(e)}")
                return {"success": False, "error": str(e)}

            response_data = response.json()
            if response.is_success and response_data.get("status"):
                return {"success": True, "data": response_data.get("data"), "reference": reference}
            else:
                error_msg = response_data.get("message", "Unknown error")
                logger.error(f"Paystack API error initiating transfer: {error_msg}")
                return {"success": False, "error": error_msg}
                
    async def verify_transfer(self, reference: str):
        url = f"{self.base_url}/transfer/verify/{reference}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"Paystack API error verifying transfer: {str(e)}")
                return {"status": False, "message": str(e)}

paystack_service = PaystackService()
