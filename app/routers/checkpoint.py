"""
Checkpoint API Routes
Core health screening and journey tracking endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

from app.core.database import get_db
from app.core.redis_client import get_redis
from app.schemas.checkpoint_schemas import (
    CheckpointSubmitRequest,
    CheckpointResponse,
    JourneyResponse,
    JourneyHistoryItem
)
from app.services.checkpoint_service import CheckpointService
from app.dependencies import require_agent, get_current_user
from app.models.db_models import User, UserRole, CheckpointStatus


router = APIRouter(prefix="/checkpoint", tags=["Checkpoint Operations"])


@router.post("/submit", response_model=CheckpointResponse, status_code=status.HTTP_201_CREATED)
async def submit_checkpoint(
    request: CheckpointSubmitRequest,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis),
    agent: User = Depends(require_agent)
):
    """
    Submit health screening at checkpoint

    **Requires**: AGENT role

    **Flow**:
    1. Validate traveler and checkpoint
    2. Generate ICD-10 codes from symptoms
    3. Compress data to payload
    4. Run ML risk assessment
    5. Determine checkpoint status (GREEN/AMBER/RED)
    6. Trigger alerts if needed
    7. Auto-create case if RED

    Returns comprehensive response with risk assessment and actions taken.
    """
    checkpoint_service = CheckpointService(db, redis_conn, agent.id)
    return await checkpoint_service.process_checkpoint(request)


@router.get("/journey/{traveler_id}", response_model=JourneyResponse)
async def get_journey(
    traveler_id: int,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
):
    """
    Get journey history for a traveler (all checkpoints)

    **Requires**: Authentication (TRAVELER can only see own journey, AGENT/ADMIN can see any)
    """
    # Authorization check
    if current_user.role == UserRole.TRAVELER and current_user.id != traveler_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own journey"
        )

    checkpoint_service = CheckpointService(db, redis_conn, current_user.id)
    journey = await checkpoint_service.get_journey_for_traveler(traveler_id)

    if not journey:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No journey history found for this traveler"
        )

    # Determine current status (from last checkpoint)
    last_checkpoint = journey[-1]
    current_status = CheckpointStatus(last_checkpoint["checkpoint_status"])

    # Build response
    return JourneyResponse(
        traveler_id=traveler_id,
        pnr=journey[0].get("pnr", "N/A"),  # PNR from first checkpoint
        checkpoints=[
            JourneyHistoryItem(**cp) for cp in journey
        ],
        total_checkpoints=len(journey),
        current_status=current_status
    )


@router.get("/history/{pnr}")
async def get_history_by_pnr(
    pnr: str,
    db: AsyncSession = Depends(get_db),
    redis_conn: redis.Redis = Depends(get_redis),
    agent: User = Depends(require_agent)
):
    """
    Get journey history by PNR (for agents at checkpoint)

    **Requires**: AGENT role

    Useful for quick lookup when traveler arrives at checkpoint.
    """
    from sqlalchemy import select
    from app.models.db_models import HealthRecord

    result = await db.execute(
        select(HealthRecord)
        .where(HealthRecord.pnr == pnr)
        .order_by(HealthRecord.created_at.asc())
    )
    records = result.scalars().all()

    if not records:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No records found for PNR: {pnr}"
        )

    # Return basic history
    history = []
    for record in records:
        history.append({
            "health_record_id": record.id,
            "traveler_id": record.traveler_id,
            "checkpoint_id": record.checkpoint_id,
            "temperature": record.temperature,
            "checkpoint_status": record.checkpoint_status.value,
            "risk_score": record.ml_risk_score,
            "screened_at": record.created_at.isoformat()
        })

    return {
        "pnr": pnr,
        "traveler_id": records[0].traveler_id,
        "total_checkpoints": len(history),
        "history": history
    }
