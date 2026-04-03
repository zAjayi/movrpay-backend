from fastapi import APIRouter

router = APIRouter()

@router.post("/korapay")
def receive_webhook():
    return {"message": "webhook"}
