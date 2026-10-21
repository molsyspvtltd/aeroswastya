"""
FastAPI Dependencies
JWT authentication and role-based access control
"""
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError
from app.core.database import get_db
from app.core.security import decode_token
from app.core.config import settings
from app.models.db_models import User, UserRole
from app.services.auth_service import AuthService
from app.core.redis_client import get_redis
from typing import Optional
import redis.asyncio as redis


# HTTP Bearer token scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis)
) -> User:
    """
    Dependency to get current authenticated user from JWT

    Args:
        credentials: Bearer token from Authorization header
        db: Database session
        redis_conn: Redis connection

    Returns:
        Current User object

    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)

        # Extract user_id from 'sub' claim
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception

        user_id = int(user_id_str)

    except (JWTError, ValueError):
        raise credentials_exception

    # Get user from database
    auth_service = AuthService(db, redis_conn)
    user = await auth_service.get_user_by_id(user_id)

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    return user


# ============== ROLE-BASED ACCESS CONTROL ==============

async def require_traveler(current_user: User = Depends(get_current_user)) -> User:
    """Require TRAVELER role"""
    if current_user.role != UserRole.TRAVELER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires TRAVELER role"
        )
    return current_user


async def require_agent(current_user: User = Depends(get_current_user)) -> User:
    """Require AGENT role"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires AGENT role"
        )
    return current_user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require ADMIN role"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires ADMIN role"
        )
    return current_user


async def require_agent_or_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require AGENT or ADMIN role"""
    if current_user.role not in [UserRole.AGENT, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires AGENT or ADMIN role"
        )
    return current_user


# ============== INTERNAL API TOKEN ==============

async def require_internal_token(
    x_internal_token: Optional[str] = Header(None)
) -> bool:
    """
    Require internal API token for sensitive operations (e.g., steganography)

    Args:
        x_internal_token: Token from X-Internal-Token header

    Returns:
        True if valid

    Raises:
        HTTPException: If token is missing or invalid
    """
    if not x_internal_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Internal-Token header"
        )

    if x_internal_token != settings.INTERNAL_API_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid internal token"
        )

    return True
