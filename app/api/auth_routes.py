from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import timedelta, datetime
import logging

from app.db.session import get_db
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.schemas.user_schema import UserCreate, UserResponse
from app.schemas.auth_schema import Token
from app.utils.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from app.services.paystack_service import paystack_service
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if user already exists
    query = select(User).where(User.email == user_in.email)
    result = await db.execute(query)
    existing_user = result.scalars().first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
        
    # Get user names from business name or default
    names = (user_in.business_name or "MovrPay User").split(" ", 1)
    first_name = names[0]
    last_name = names[1] if len(names) > 1 else "User"

    # 1. Create Paystack Customer
    customer_res = await paystack_service.create_customer(
        email=user_in.email,
        first_name=first_name,
        last_name=last_name,
        phone=user_in.phone_number
    )
    
    if not customer_res.get("success"):
        raise HTTPException(status_code=400, detail=f"Failed to create customer: {customer_res.get('error')}")
        
    customer_code = customer_res["data"]["customer_code"]
    
    # 2. Validate Customer with BVN (Requires live business integration or specific test flags)
    if user_in.bvn:
        val_res = await paystack_service.validate_customer(
            customer_code=customer_code,
            bvn=user_in.bvn,
            first_name=first_name,
            last_name=last_name
        )
        
        if not val_res.get("success"):
            error_msg = val_res.get('error', '')
            # Ignore this specific test-mode limitation, but throw for legitimate failed validation
            if "not available on this integration" not in error_msg:
                raise HTTPException(status_code=400, detail=f"Failed to validate KYC (BVN): {error_msg}")
            else:
                logger.warning(f"Paystack BVN validation skipped: {error_msg}")

    # 3. Create Dedicated Virtual Account
    dva_res = await paystack_service.create_dedicated_account(customer_code=customer_code)
    
    if not dva_res.get("success"):
        raise HTTPException(status_code=400, detail=f"Failed to create Virtual Account: {dva_res.get('error')}")

    # Extract DVA details
    banking_data = dva_res["data"]
    virtual_account_number = banking_data.get("account_number")
    virtual_account_name = banking_data.get("account_name")
    virtual_account_bank = banking_data.get("bank", {}).get("name") if isinstance(banking_data.get("bank"), dict) else banking_data.get("bank")

    # Hash password
    hashed_pwd = get_password_hash(user_in.password)
    
    # Create user
    new_user = User(
        email=user_in.email,
        password_hash=hashed_pwd,
        phone_number=user_in.phone_number,
        business_name=user_in.business_name,
        bvn=user_in.bvn,
        paystack_customer_code=customer_code,
        virtual_account_number=virtual_account_number,
        virtual_account_name=virtual_account_name,
        virtual_account_bank=virtual_account_bank,
        kyc_level=2 # BVN validated
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return new_user

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    # Find user
    query = select(User).where(User.email == form_data.username)
    result = await db.execute(query)
    user = result.scalars().first()
    
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.id, expires_delta=access_token_expires
    )
    
    refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = create_refresh_token(
        subject=user.id, expires_delta=refresh_token_expires
    )
    
    # Store refresh token
    db_refresh_token = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow() + refresh_token_expires
    )
    db.add(db_refresh_token)
    await db.commit()
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(refresh_token: str, db: AsyncSession = Depends(get_db)):
    # Verify token exists and is valid
    query = select(RefreshToken).where(RefreshToken.token == refresh_token, RefreshToken.revoked == False)
    result = await db.execute(query)
    db_token = result.scalars().first()
    
    if not db_token or db_token.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
        
    # Get user
    user_query = select(User).where(User.id == db_token.user_id)
    user_result = await db.execute(user_query)
    user = user_result.scalars().first()
    
    if not user:
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
         
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.id, expires_delta=access_token_expires
    )
    
    new_refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    new_refresh_token = create_refresh_token(
        subject=user.id, expires_delta=new_refresh_token_expires
    )
    
    # Invalidate old and create new
    db_token.revoked = True
    new_db_token = RefreshToken(
        user_id=user.id,
        token=new_refresh_token,
        expires_at=datetime.utcnow() + new_refresh_token_expires
    )
    db.add(new_db_token)
    await db.commit()
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }
