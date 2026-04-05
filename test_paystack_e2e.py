import asyncio
from app.services.paystack_service import paystack_service

async def test_paystack():
    print("========================================")
    print("1. Testing Paystack Wallet Funding Init")
    print("========================================")
    init_res = await paystack_service.initialize_transaction(
        email="test@movrpay.com",
        amount=100.0,
        currency="NGN"
    )
    print("Init Result:", init_res)
    
    if init_res.get("success"):
        ref = init_res["reference"]
        print("\n========================================")
        print(f"2. Testing Verification for {ref}")
        print("========================================")
        verify_res = await paystack_service.verify_transaction(ref)
        print("Verify Result:", verify_res.get("data", {}).get("status") or verify_res)

    print("\n========================================")
    print("3. Testing Transfer Recipient Creation")
    print("========================================")
    # Using 058 (GTBank) and generic Nuban
    rec_res = await paystack_service.create_transfer_recipient(
        name="John Doe",
        account_number="0000000000",
        bank_code="057", 
        currency="NGN"
    )
    print("Recipient Result:", rec_res)

    if rec_res.get("success"):
        rcp_code = rec_res["data"]["recipient_code"]
        print("\n========================================")
        print(f"4. Testing Transfer Initiation to {rcp_code}")
        print("========================================")
        
        trx_res = await paystack_service.initiate_transfer(
            amount=50.0,
            recipient_code=rcp_code,
            narration="Test Payout E2E"
        )
        print("Transfer Result:", trx_res)
        
        if trx_res.get("success"):
            out_ref = trx_res["reference"]
            print("\n========================================")
            print(f"5. Testing Transfer Verification for {out_ref}")
            print("========================================")
            ver_out = await paystack_service.verify_transfer(out_ref)
            print("Transfer Verify:", ver_out.get("data", {}).get("status") or ver_out)

if __name__ == "__main__":
    asyncio.run(test_paystack())