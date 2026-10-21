"""
Pydantic schemas for authentication endpoints
Request/response validation models
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from app.models.db_models import UserRole
import re


# ============== REGISTRATION ==============

class RegisterRequest(BaseModel):
    """User registration request"""
    phone: str = Field(..., description="Phone number with country code, e.g., +254712345678")
    full_name: str = Field(..., min_length=2, max_length=255)
    role: UserRole = Field(default=UserRole.TRAVELER)
    email: Optional[str] = None
    passport_number: Optional[str] = Field(None, max_length=20)
    nationality: Optional[str] = Field(None, max_length=100)
    checkpoint_id: Optional[int] = Field(None, description="Required for AGENT role")

    @validator("phone")
    def validate_phone(cls, v):
        """Validate phone number format"""
        # Remove spaces and dashes
        cleaned = v.replace(" ", "").replace("-", "")

        # Must start with + and have 10-15 digits
        if not re.match(r"^\+\d{10,15}$", cleaned):
            raise ValueError("Phone must start with + and contain 10-15 digits")

        return cleaned

    @validator("checkpoint_id")
    def validate_agent_checkpoint(cls, v, values):
        """Agents must have checkpoint_id"""
        if values.get("role") == UserRole.AGENT and not v:
            raise ValueError("checkpoint_id is required for AGENT role")
        return v


class RegisterResponse(BaseModel):
    """User registration response"""
    user_id: int
    phone: str
    role: UserRole
    message: str = "User registered successfully"


# ============== OTP ==============

class OTPSendRequest(BaseModel):
    """Request to send OTP"""
    phone: str = Field(..., description="Phone number with country code")

    @validator("phone")
    def validate_phone(cls, v):
        """Validate phone number format"""
        cleaned = v.replace(" ", "").replace("-", "")
        if not re.match(r"^\+\d{10,15}$", cleaned):
            raise ValueError("Phone must start with + and contain 10-15 digits")
        return cleaned


class OTPSendResponse(BaseModel):
    """OTP send confirmation"""
    message: str = "OTP sent successfully"
    expires_in_seconds: int = 300  # 5 minutes
    user_exists: bool = Field(..., description="True if user already registered, False if new user needs to provide registration data")


class OTPVerifyRequest(BaseModel):
    """OTP verification request - also handles new user registration"""
    phone: str
    otp: str = Field(..., min_length=6, max_length=6, description="6-digit OTP")

    # Optional fields for new user registration (if user doesn't exist)
    role: Optional[UserRole] = Field(None, description="Required for new users")
    full_name: Optional[str] = Field(None, min_length=2, max_length=255, description="Required for new users")
    email: Optional[str] = None
    passport_number: Optional[str] = Field(None, max_length=20)
    nationality: Optional[str] = Field(None, max_length=100)
    checkpoint_id: Optional[int] = Field(None, description="Required for new AGENT users")

    @validator("otp")
    def validate_otp(cls, v):
        """Ensure OTP is numeric"""
        if not v.isdigit():
            raise ValueError("OTP must be 6 digits")
        return v


# ============== TOKENS ==============

class AuthTokens(BaseModel):
    """Authentication tokens"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(3600, description="Access token expiration in seconds")


class TokenResponse(BaseModel):
    """JWT token response - matches mobile app structure"""
    tokens: AuthTokens
    user: "UserInfo"


class UserInfo(BaseModel):
    """User information in token response"""
    id: int
    phone: str
    role: UserRole
    full_name: str
    email: Optional[str]
    checkpoint_id: Optional[int]


class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str


class RefreshTokenResponse(BaseModel):
    """New access token after refresh"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


# ============== CURRENT USER ==============

class CurrentUserResponse(BaseModel):
    """Current authenticated user details"""
    id: int
    phone: str
    role: UserRole
    full_name: str
    email: Optional[str]
    passport_number: Optional[str]
    nationality: Optional[str]
    checkpoint_id: Optional[int]
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


class UpdateProfileRequest(BaseModel):
    """Update user profile request"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    email: Optional[str] = None
    passport_number: Optional[str] = Field(None, max_length=20)
    nationality: Optional[str] = Field(None, max_length=100)

    class Config:
        # Only allow non-None fields to be updated
        exclude_none = True
