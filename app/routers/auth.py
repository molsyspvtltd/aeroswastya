"""
Authentication API Routes
Handles registration, OTP flow, and token management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

from app.core.database import get_db
from app.core.redis_client import get_redis
from app.schemas.auth_schemas import (
    RegisterRequest,
    RegisterResponse,
    OTPSendRequest,
    OTPSendResponse,
    OTPVerifyRequest,
    TokenResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    CurrentUserResponse,
    UpdateProfileRequest
)
from app.services.auth_service import AuthService
from app.dependencies import get_current_user
from app.models.db_models import User


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis)
):
    """
    Register a new user (TRAVELER or AGENT)

    - **phone**: Phone number with country code (e.g., +254712345678)
    - **full_name**: User's full name
    - **role**: TRAVELER or AGENT (default: TRAVELER)
    - **checkpoint_id**: Required for AGENT role
    """
    auth_service = AuthService(db, redis_conn)
    return await auth_service.register_user(request)


@router.post("/otp/send", response_model=OTPSendResponse)
async def send_otp(
    request: OTPSendRequest,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis)
):
    """
    Send OTP to user's phone via Twilio SMS

    - **phone**: Registered phone number

    OTP expires in 5 minutes.
    """
    auth_service = AuthService(db, redis_conn)
    return await auth_service.send_otp(request.phone)


@router.post("/otp/verify", response_model=TokenResponse)
async def verify_otp(
    request: OTPVerifyRequest,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis)
):
    """
    Verify OTP and issue JWT tokens
    If user doesn't exist, also registers them with provided data

    - **phone**: Phone number
    - **otp**: 6-digit OTP received via SMS
    - **role**: User role (required for new users)
    - **full_name**: Full name (required for new users)
    - **email**: Email (optional)
    - **passport_number**: Passport number (optional)
    - **nationality**: Nationality (optional)
    - **checkpoint_id**: Checkpoint ID (required for new agents)

    Returns access_token and refresh_token.
    """
    auth_service = AuthService(db, redis_conn)
    return await auth_service.verify_otp(
        phone=request.phone,
        otp=request.otp,
        role=request.role,
        full_name=request.full_name,
        email=request.email,
        passport_number=request.passport_number,
        nationality=request.nationality,
        checkpoint_id=request.checkpoint_id
    )


@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis)
):
    """
    Refresh access token using refresh token

    - **refresh_token**: Valid refresh token

    Returns new access_token.
    """
    auth_service = AuthService(db, redis_conn)
    return await auth_service.refresh_access_token(request.refresh_token)


@router.get("/me", response_model=CurrentUserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's information

    Requires: Valid JWT access token in Authorization header
    """
    return CurrentUserResponse(
        id=current_user.id,
        phone=current_user.phone,
        role=current_user.role,
        full_name=current_user.full_name,
        email=current_user.email,
        passport_number=current_user.passport_number,
        nationality=current_user.nationality,
        checkpoint_id=current_user.checkpoint_id,
        is_active=current_user.is_active,
        created_at=current_user.created_at.isoformat()
    )


@router.patch("/me", response_model=CurrentUserResponse)
async def update_current_user_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user's profile information

    Requires: Valid JWT access token in Authorization header

    Only provided fields will be updated. Fields set to null are ignored.
    Users can update: full_name, email, passport_number, nationality
    Phone and role cannot be changed via this endpoint.
    """
    # Update only provided fields
    if request.full_name is not None:
        current_user.full_name = request.full_name
    if request.email is not None:
        current_user.email = request.email
    if request.passport_number is not None:
        current_user.passport_number = request.passport_number
    if request.nationality is not None:
        current_user.nationality = request.nationality

    # Save changes
    await db.commit()
    await db.refresh(current_user)

    return CurrentUserResponse(
        id=current_user.id,
        phone=current_user.phone,
        role=current_user.role,
        full_name=current_user.full_name,
        email=current_user.email,
        passport_number=current_user.passport_number,
        nationality=current_user.nationality,
        checkpoint_id=current_user.checkpoint_id,
        is_active=current_user.is_active,
        created_at=current_user.created_at.isoformat()
    )
