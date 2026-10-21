"""
Authentication Service
Handles user registration, OTP flow, and JWT token management
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from twilio.rest import Client
from app.models.db_models import User, UserRole
from app.schemas.auth_schemas import (
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
    UserInfo
)
from app.core.security import generate_otp, create_access_token, create_refresh_token
from app.core.config import settings
from app.core.redis_client import RedisKeys
from datetime import datetime
from typing import Optional
from fastapi import HTTPException, status
import redis.asyncio as redis


class AuthService:
    """Authentication business logic"""

    def __init__(self, db: AsyncSession, redis_conn: redis.Redis):
        self.db = db
        self.redis = redis_conn
        self.twilio_client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )

    async def register_user(self, request: RegisterRequest) -> RegisterResponse:
        """
        Register a new user (TRAVELER or AGENT)

        Args:
            request: Registration data

        Returns:
            RegisterResponse with user_id

        Raises:
            HTTPException: If phone already exists
        """
        # Check if phone already exists
        result = await self.db.execute(
            select(User).where(User.phone == request.phone)
        )
        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Phone number already registered"
            )

        # Create new user
        new_user = User(
            phone=request.phone,
            full_name=request.full_name,
            role=request.role,
            email=request.email,
            passport_number=request.passport_number,
            nationality=request.nationality,
            checkpoint_id=request.checkpoint_id,
        )

        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)

        return RegisterResponse(
            user_id=new_user.id,
            phone=new_user.phone,
            role=new_user.role
        )

    async def send_otp(self, phone: str) -> dict:
        """
        Generate and send OTP via Twilio SMS
        Note: This endpoint only sends OTP. User registration happens after OTP verification.

        Args:
            phone: Phone number with country code

        Returns:
            Dict with success message and user_exists flag

        Raises:
            HTTPException: If SMS fails
        """
        # Check if user exists
        result = await self.db.execute(
            select(User).where(User.phone == phone)
        )
        user = result.scalar_one_or_none()
        user_exists = user is not None

        # Generate OTP
        otp = generate_otp()

        # Store in Redis with 5-minute expiration
        otp_key = RedisKeys.otp(phone)
        await self.redis.setex(otp_key, 300, otp)  # 300 seconds = 5 minutes

        # Send via Twilio (with fallback for development)
        try:
            message = self.twilio_client.messages.create(
                body=f"Your AeroHealth Sentinel OTP is: {otp}. Valid for 5 minutes.",
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            print(f"✅ OTP sent via Twilio: {message.sid}")
        except Exception as e:
            # Development fallback: log OTP to console
            if settings.DEBUG:
                print(f"⚠️ Twilio failed (DEBUG mode): OTP for {phone} is {otp}")
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to send OTP: {str(e)}"
                )

        return {
            "message": "OTP sent successfully",
            "expires_in_seconds": 300,
            "user_exists": user_exists
        }

    async def verify_otp(
        self,
        phone: str,
        otp: str,
        role: Optional[UserRole] = None,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
        passport_number: Optional[str] = None,
        nationality: Optional[str] = None,
        checkpoint_id: Optional[int] = None
    ) -> TokenResponse:
        """
        Verify OTP and issue JWT tokens
        If user doesn't exist, creates new user with provided data

        Args:
            phone: Phone number
            otp: 6-digit OTP
            role: User role (required for new users)
            full_name: Full name (required for new users)
            email: Email address (optional)
            passport_number: Passport number (optional, for travelers)
            nationality: Nationality (optional)
            checkpoint_id: Checkpoint ID (required for agents)

        Returns:
            TokenResponse with access and refresh tokens

        Raises:
            HTTPException: If OTP is invalid or expired, or required fields missing for new user
        """
        # Get stored OTP from Redis
        otp_key = RedisKeys.otp(phone)
        stored_otp = await self.redis.get(otp_key)

        if not stored_otp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP expired or not found. Please request a new one."
            )

        if stored_otp != otp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid OTP"
            )

        # OTP is valid - delete it (single use)
        await self.redis.delete(otp_key)

        # Get or create user
        result = await self.db.execute(
            select(User).where(User.phone == phone)
        )
        user = result.scalar_one_or_none()

        if not user:
            # New user - validate required fields
            if not role or not full_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="role and full_name are required for new user registration"
                )

            # Note: checkpoint_id is optional during registration
            # Agents can be assigned to checkpoints later by admin

            # Create new user
            user = User(
                phone=phone,
                role=role,
                full_name=full_name,
                email=email,
                passport_number=passport_number,
                nationality=nationality,
                checkpoint_id=checkpoint_id
            )
            self.db.add(user)
            await self.db.commit()
            await self.db.refresh(user)

        # Generate JWT tokens
        token_data = {
            "sub": str(user.id),
            "phone": user.phone,
            "role": user.role.value
        }

        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        # Store session in Redis (24 hours)
        session_key = RedisKeys.session(user.id)
        await self.redis.setex(
            session_key,
            86400,  # 24 hours
            access_token
        )

        from app.schemas.auth_schemas import AuthTokens

        return TokenResponse(
            tokens=AuthTokens(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer",
                expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
            ),
            user=UserInfo(
                id=user.id,
                phone=user.phone,
                role=user.role,
                full_name=user.full_name,
                email=user.email,
                checkpoint_id=user.checkpoint_id
            )
        )

    async def refresh_access_token(self, refresh_token: str) -> dict:
        """
        Issue new access token using refresh token

        Args:
            refresh_token: Valid refresh token

        Returns:
            Dict with new access_token

        Raises:
            HTTPException: If refresh token is invalid
        """
        from app.core.security import decode_token
        from jose import JWTError

        try:
            payload = decode_token(refresh_token)

            # Verify it's a refresh token
            if payload.get("type") != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type"
                )

            # Check if token is revoked (optional - check Redis blacklist)
            jti = payload.get("jti")
            if jti:
                revoked_key = RedisKeys.refresh_token(jti)
                if await self.redis.exists(revoked_key):
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Token has been revoked"
                    )

            # Generate new access token
            token_data = {
                "sub": payload.get("sub"),
                "phone": payload.get("phone"),
                "role": payload.get("role")
            }

            new_access_token = create_access_token(token_data)

            return {
                "access_token": new_access_token,
                "token_type": "bearer",
                "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }

        except JWTError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid refresh token: {str(e)}"
            )

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID

        Args:
            user_id: User ID

        Returns:
            User object or None
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
