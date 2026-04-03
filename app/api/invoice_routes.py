from fastapi import APIRouter

router = APIRouter()

@router.post("/")
def create():
    return {"message": "invoice"}
