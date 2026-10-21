"""
Wearable API Routes
Live readings, sync, history, and mock OAuth endpoints
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis
from typing import List, Dict, Optional
import uuid
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.redis_client import get_redis
from app.services.wearable_service import WearableService, WearableSimulator
from app.dependencies import require_traveler, get_current_user
from app.models.db_models import User, UserRole, WearableReading
from pydantic import BaseModel


router = APIRouter(prefix="/wearable", tags=["Wearable Integration"])


class SyncRequest(BaseModel):
    """Batch sync readings"""
    readings: List[Dict]


@router.get("/live/{traveler_id}")
async def get_live_reading(
    traveler_id: int,
    profile: str = Query("HEALTHY", description="HEALTHY, FEVER_DEVELOPING, CRITICAL, EBOLA_SCENARIO_B"),
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
):
    """
    Get live simulated wearable reading

    **Requires**: Authentication (TRAVELER can only see own data, AGENT/ADMIN can see any)

    **Profiles**:
    - HEALTHY: Normal vitals
    - FEVER_DEVELOPING: Gradual temperature increase
    - CRITICAL: Severe symptoms
    - EBOLA_SCENARIO_B: Ebola scenario simulation

    Cached for 30 seconds.
    """
    # Authorization check
    if current_user.role == UserRole.TRAVELER and current_user.id != traveler_id:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own wearable data"
        )

    wearable_service = WearableService(db, redis_conn)
    return await wearable_service.get_live_reading(traveler_id, profile)


@router.post("/sync")
async def sync_readings(
    request: SyncRequest,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis),
    traveler: User = Depends(require_traveler)
):
    """
    Sync batch of wearable readings to database

    **Requires**: TRAVELER role

    Travelers can sync their own wearable device data.
    """
    wearable_service = WearableService(db, redis_conn)
    count = await wearable_service.sync_readings(traveler.id, request.readings)

    return {
        "message": "Readings synced successfully",
        "count": count
    }


@router.get("/history/{traveler_id}")
async def get_history(
    traveler_id: int,
    hours: int = Query(24, ge=1, le=168, description="Hours of history (1-168)"),
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
):
    """
    Get historical wearable readings

    **Requires**: Authentication (TRAVELER can only see own data, AGENT/ADMIN can see any)

    Returns time-series data for trend visualization.
    """
    # Authorization check
    if current_user.role == UserRole.TRAVELER and current_user.id != traveler_id:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own wearable data"
        )

    wearable_service = WearableService(db, redis_conn)
    history = await wearable_service.get_history(traveler_id, hours)

    return {
        "traveler_id": traveler_id,
        "hours": hours,
        "count": len(history),
        "readings": history
    }


@router.get("/simulate/time-series")
async def simulate_time_series(
    profile: str = Query("HEALTHY", description="Health profile"),
    hours: int = Query(24, ge=1, le=168),
    interval_minutes: int = Query(30, ge=5, le=120),
    _: User = Depends(get_current_user)
):
    """
    Generate simulated time-series data (for testing/demo)

    **Requires**: Authentication

    Useful for frontend development and demo visualization.
    """
    readings = WearableSimulator.generate_time_series(profile, hours, interval_minutes)

    return {
        "profile": profile,
        "hours": hours,
        "interval_minutes": interval_minutes,
        "count": len(readings),
        "readings": readings
    }


# ============== MOCK OAUTH2 ENDPOINTS (FOR PROTOTYPING) ==============

@router.get("/connect/{provider}")
async def connect_wearable(
    provider: str,
    current_user: User = Depends(get_current_user)
):
    """
    **MOCK OAuth2 Connect Endpoint** (for prototyping without real OAuth)

    Simulates OAuth flow for wearable providers:
    - FITBIT
    - APPLE_HEALTH
    - GARMIN
    - WHOOP

    **How it works (MOCK):**
    1. Traveler clicks "Connect Fitbit" in mobile app
    2. App calls this endpoint
    3. Returns synthetic auth URL (in production: real OAuth URL)
    4. Mock callback grants fake access token
    5. Stores synthetic connection in database

    **In production:** Replace with real OAuth2 URLs:
    - Fitbit: https://www.fitbit.com/oauth2/authorize
    - Apple: https://appleid.apple.com/auth/authorize
    - Garmin: https://connect.garmin.com/oauthConfirm
    - WHOOP: https://api.whoop.com/oauth/authorize
    """
    valid_providers = ["FITBIT", "APPLE_HEALTH", "GARMIN", "WHOOP"]

    if provider.upper() not in valid_providers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid provider. Choose from: {', '.join(valid_providers)}"
        )

    # Generate mock OAuth state token
    state_token = str(uuid.uuid4())

    # Store state in Redis (expires in 10 minutes)
    redis_conn = await get_redis()
    await redis_conn.setex(
        f"oauth:state:{state_token}",
        600,  # 10 minutes
        f"{current_user.id}:{provider.upper()}"
    )

    # Mock authorization URL
    mock_auth_url = (
        f"https://mock-oauth.aerohealth.dev/authorize?"
        f"provider={provider.lower()}&"
        f"state={state_token}&"
        f"user_id={current_user.id}"
    )

    return {
        "provider": provider.upper(),
        "auth_url": mock_auth_url,
        "state": state_token,
        "message": f"MOCK OAuth flow initiated. In production, this would redirect to {provider}'s OAuth page.",
        "instructions": "Call /wearable/callback with this state token to complete mock connection."
    }


@router.get("/callback")
async def oauth_callback(
    state: str,
    code: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    **MOCK OAuth2 Callback Endpoint** (for prototyping)

    Handles OAuth callback after user authorizes.

    **Query params:**
    - state: State token from /connect
    - code: Authorization code (mock)
    - error: Error if user denied access

    **In production:** Exchange code for real access token via provider API
    """
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth authorization failed: {error}"
        )

    if not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing state parameter"
        )

    # Verify state token
    redis_conn = await get_redis()
    state_data = await redis_conn.get(f"oauth:state:{state}")

    if not state_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired state token"
        )

    # Parse state data
    user_id, provider = state_data.decode('utf-8').split(':')
    user_id = int(user_id)

    # Generate mock access token and refresh token
    mock_access_token = f"mock_access_{uuid.uuid4().hex[:32]}"
    mock_refresh_token = f"mock_refresh_{uuid.uuid4().hex[:32]}"
    mock_provider_user_id = f"{provider.lower()}_user_{uuid.uuid4().hex[:16]}"

    # Create wearable reading record to store OAuth connection
    connection_record = WearableReading(
        traveler_id=user_id,
        provider=provider,
        provider_user_id=mock_provider_user_id,
        access_token=mock_access_token,
        refresh_token=mock_refresh_token,
        token_expires_at=datetime.utcnow() + timedelta(days=60),  # Mock 60-day expiry
        # Initial synthetic reading
        heart_rate=75,
        temperature=36.6,
        spo2=98.0,
        steps=0,
        device_id=f"{provider.lower()}_device_123"
    )

    db.add(connection_record)
    await db.commit()
    await db.refresh(connection_record)

    # Clean up state token
    await redis_conn.delete(f"oauth:state:{state}")

    return {
        "success": True,
        "provider": provider,
        "provider_user_id": mock_provider_user_id,
        "connection_id": connection_record.id,
        "message": f"MOCK OAuth connection successful! {provider} is now connected (synthetic data).",
        "token_expires_at": connection_record.token_expires_at.isoformat(),
        "note": "This is a mock connection with synthetic tokens. In production, real OAuth tokens would be stored (encrypted)."
    }


@router.get("/connections")
async def get_wearable_connections(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of connected wearable devices/providers.

    Returns all OAuth connections for the current user.
    """
    from sqlalchemy import select

    # Get all connections (distinct providers)
    result = await db.execute(
        select(WearableReading)
        .where(WearableReading.traveler_id == current_user.id)
        .where(WearableReading.provider.isnot(None))
        .order_by(WearableReading.synced_at.desc())
    )

    readings = result.scalars().all()

    # Group by provider (latest connection per provider)
    connections = {}
    for reading in readings:
        if reading.provider not in connections:
            connections[reading.provider] = {
                "provider": reading.provider,
                "provider_user_id": reading.provider_user_id,
                "device_id": reading.device_id,
                "connected_at": reading.synced_at.isoformat() if reading.synced_at else None,
                "token_expires_at": reading.token_expires_at.isoformat() if reading.token_expires_at else None,
                "is_expired": reading.token_expires_at < datetime.utcnow() if reading.token_expires_at else False
            }

    return {
        "traveler_id": current_user.id,
        "connections": list(connections.values()),
        "total_providers": len(connections)
    }


@router.delete("/disconnect/{provider}")
async def disconnect_wearable(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Disconnect a wearable provider.

    Removes OAuth connection and stops data sync.

    **In production:** Also revoke token via provider API
    """
    from sqlalchemy import delete

    # Delete all readings for this provider
    result = await db.execute(
        delete(WearableReading)
        .where(WearableReading.traveler_id == current_user.id)
        .where(WearableReading.provider == provider.upper())
    )

    await db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{provider} is not connected"
        )

    return {
        "success": True,
        "provider": provider.upper(),
        "message": f"{provider} disconnected successfully. {result.rowcount} records removed."
    }
