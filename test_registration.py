import asyncio
from app.api.auth_routes import register
from app.schemas.user_schema import UserCreate
from app.db.session import AsyncSessionLocal
import sys

async def run_test():
    user_data = UserCreate(
        email="test_end_to_end@mail.com",
        phone_number="09012345678",
        business_name="E2E Test Corp",
        password="securepassword123!",
        bvn="00000000000" # Paystack test BVN
    )
    
    try:
        async with AsyncSessionLocal() as db:
            print(f"Creating user with Paystack DVA...")
            result = await register(user_in=user_data, db=db)
            print("Registration Successful!")
            print(f"Database ID: {result.id}")
            print(f"Customer Code: {result.paystack_customer_code}")
            print(f"DVA Number: {result.virtual_account_number}")
            print(f"Bank: {result.virtual_account_bank}")
            print(f"Account Name: {result.virtual_account_name}")
            
    except Exception as e:
        print(f"Registration Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run_test())