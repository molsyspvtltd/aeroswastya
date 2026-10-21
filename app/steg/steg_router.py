# app/steg/steg_router.py
"""
Steganography FastAPI Router — INTERNAL SERVICE ONLY.

CRITICAL SECURITY RULES FOR THIS ROUTER:
1. Every endpoint requires the X-Internal-Token header.
   This is a shared secret between backend services — NOT a user JWT.
2. These endpoints are NEVER exposed publicly.
   In production: these routes must be blocked at the nginx/load balancer level.
   Only the backend itself can call these endpoints (e.g., from checkpoint_service.py).
3. No TRAVELER or AGENT JWT token grants access here.
   Even an authenticated user cannot call /steg/embed or /steg/extract directly.
4. In docker-compose, the steg service runs on an internal network only.
5. All requests are logged with IP address.

HOW CHECKPOINT SERVICE USES THIS:
The checkpoint_service.py calls these endpoints via httpx (internal HTTP call)
with the X-Internal-Token header. This keeps steg logic in its own module
while allowing the checkpoint flow to trigger it.

ALTERNATIVE INTEGRATION (simpler for prototype):
Checkpoint service can import StegService directly and call it as a Python function.
In that case, this router is only needed if you want a separate microservice later.
For the prototype, direct Python import is fine.
"""

from fastapi import APIRouter, Depends, Request, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.dependencies import require_internal_token
from app.steg.steg_service import StegService
from app.steg.steg_queue import StegQueue
from app.core.redis_client import redis_client
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import tempfile
import os
from loguru import logger

router = APIRouter(
    prefix="/steg",
    tags=["Steganography — INTERNAL ONLY"],
    # Note: in production nginx config, block all /steg/* routes from public internet
)


class EmbedRequest(BaseModel):
    traveler_id: str
    pnr: str
    health_record_id: str
    checkpoint_number: int
    airport_code: str
    icd10_payload_str: str
    agent_id: Optional[str] = None
    geo_latitude: Optional[float] = None
    geo_longitude: Optional[float] = None
    temperature: float = 0.0
    heart_rate: int = 0
    respiration_rate: int = 0
    weight: float = 0.0
    swab_result: str = "PENDING"
    status: str = "WATCH"
    icd10_codes: Optional[List[str]] = None


class ExtractRequest(BaseModel):
    traveler_id: str
    pnr: str
    steg_photo_path: str
    verify_integrity: bool = True


@router.post("/embed")
async def embed_health_data(
    data: EmbedRequest,
    photo: UploadFile = File(..., description="Traveler selfie PNG photo"),
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token),
    request: Request = None,
):
    """
    [INTERNAL ONLY] Embed encrypted health data into a traveler photo.

    Requires X-Internal-Token header. Rejects all requests without it.
    Accepts multipart/form-data with the photo as a file upload.

    Returns the steg photo path and integrity hash.
    """
    logger.warning(
        f"STEG EMBED called: traveler={data.traveler_id} | cp={data.checkpoint_number} | "
        f"ip={request.client.host if request else 'unknown'}"
    )

    # Save uploaded photo to temp file
    suffix = ".png" if photo.filename.endswith(".png") else os.path.splitext(photo.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await photo.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        service = StegService(db)
        result = await service.embed_health_data(
            traveler_id=data.traveler_id,
            pnr=data.pnr,
            health_record_id=data.health_record_id,
            checkpoint_number=data.checkpoint_number,
            airport_code=data.airport_code,
            input_photo_path=tmp_path,
            icd10_payload_str=data.icd10_payload_str,
            agent_id=data.agent_id,
            geo_latitude=data.geo_latitude,
            geo_longitude=data.geo_longitude,
            temperature=data.temperature,
            heart_rate=data.heart_rate,
            respiration_rate=data.respiration_rate,
            weight=data.weight,
            swab_result=data.swab_result,
            status=data.status,
            icd10_codes=data.icd10_codes or [],
        )
        return result
    finally:
        # Always clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@router.post("/extract")
async def extract_health_data(
    data: ExtractRequest,
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token),
    request: Request = None,
):
    """
    [INTERNAL ONLY] Extract and decrypt health data from a steg photo.

    Requires X-Internal-Token header. Rejects all requests without it.
    Verifies photo integrity (SHA-256 hash) before extracting.

    Returns the full decrypted health payload.
    """
    logger.warning(
        f"STEG EXTRACT called: traveler={data.traveler_id} | "
        f"photo={data.steg_photo_path} | "
        f"ip={request.client.host if request else 'unknown'}"
    )

    service = StegService(db)
    result = await service.extract_health_data(
        traveler_id=data.traveler_id,
        pnr=data.pnr,
        steg_photo_path=data.steg_photo_path,
        verify_integrity=data.verify_integrity,
    )
    return result


@router.get("/integrity/{traveler_id}/{checkpoint_number}")
async def verify_photo_integrity(
    traveler_id: str,
    checkpoint_number: int,
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token),
):
    """
    [INTERNAL ONLY] Verify integrity of a traveler's steg photo at a given checkpoint.
    Returns whether the photo hash matches the stored value.
    """
    from sqlalchemy import select
    from app.models.db_models import SteganographyBlob
    from app.steg.integrity import PhotoIntegrity

    result = await db.execute(
        select(SteganographyBlob).where(
            SteganographyBlob.traveler_id == traveler_id,
            SteganographyBlob.checkpoint_number == checkpoint_number,
        )
    )
    blob = result.scalar_one_or_none()

    if not blob:
        return JSONResponse(
            status_code=404,
            content={"error": f"No steg photo found for traveler {traveler_id} at checkpoint {checkpoint_number}"}
        )

    is_valid, message = PhotoIntegrity.verify_hash(blob.photo_path, blob.photo_hash)

    return {
        "traveler_id": traveler_id,
        "checkpoint_number": checkpoint_number,
        "photo_path": blob.photo_path,
        "integrity_valid": is_valid,
        "message": message,
        "stored_hash_prefix": blob.photo_hash[:16] + "...",
    }


# ============== QUEUE-BASED ENDPOINTS ==============

class EnqueueJobRequest(BaseModel):
    """Request to enqueue a steg job (async processing)"""
    job_type: str  # "EMBED" or "EXTRACT"
    traveler_id: Optional[int] = None
    health_record_id: Optional[int] = None
    payload: Optional[str] = None
    image_url: Optional[str] = None
    priority: int = 5  # 1-10, higher = more urgent


@router.post("/enqueue", status_code=status.HTTP_202_ACCEPTED)
async def enqueue_steg_job(
    request: EnqueueJobRequest,
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token)
) -> Dict[str, Any]:
    """
    [INTERNAL ONLY] Enqueue a steganography job for background processing.

    Use this for async steg operations:
    1. Submit job -> returns job_id immediately
    2. Worker processes in background
    3. Poll /status/{job_id} to check completion

    **Priority levels:**
    - 1-4: Low priority (batch processing)
    - 5-7: Normal priority (default)
    - 8-10: High priority (real-time screening)
    """
    redis_conn = await redis_client.get_client()
    queue = StegQueue(redis_conn, db)

    job_id = await queue.enqueue_job(
        job_type=request.job_type,
        traveler_id=request.traveler_id,
        health_record_id=request.health_record_id,
        payload=request.payload,
        image_url=request.image_url,
        priority=request.priority
    )

    logger.info(f"Enqueued steg job: {job_id} (type={request.job_type}, priority={request.priority})")

    return {
        "job_id": job_id,
        "status": "PENDING",
        "message": f"Job enqueued successfully. Poll /status/{job_id} for progress."
    }


@router.get("/status/{job_id}")
async def get_job_status(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token)
) -> Dict[str, Any]:
    """
    [INTERNAL ONLY] Get status of a steganography job.

    **Status values:**
    - PENDING: Waiting in queue
    - PROCESSING: Currently being processed
    - COMPLETED: Job finished successfully
    - FAILED: Job failed (see error_message)

    **Response includes:**
    - Progress percentage (0-100)
    - Output data (if completed)
    - Error message (if failed)
    - Retry attempts
    """
    redis_conn = await redis_client.get_client()
    queue = StegQueue(redis_conn, db)

    job_status = await queue.get_job_status(job_id)

    if not job_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )

    return job_status


@router.get("/queue/stats")
async def get_queue_stats(
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token)
) -> Dict[str, Any]:
    """
    [INTERNAL ONLY] Get queue statistics for monitoring.

    Returns:
    - Queue lengths (priority vs regular)
    - Job counts by status
    - Processing metrics
    """
    redis_conn = await redis_client.get_client()
    queue = StegQueue(redis_conn, db)

    stats = await queue.get_queue_stats()

    return {
        "queue_stats": stats,
        "message": "Queue statistics retrieved successfully"
    }


@router.get("/config")
async def get_steg_config(
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token)
) -> List[Dict[str, Any]]:
    """
    [INTERNAL ONLY] Get all steganography configuration settings.
    """
    from sqlalchemy import select
    from app.models.db_models import StegConfig

    result = await db.execute(select(StegConfig))
    configs = result.scalars().all()

    return [
        {
            "config_key": config.config_key,
            "config_value": config.config_value,
            "description": config.description,
            "updated_at": config.updated_at.isoformat() if config.updated_at else None
        }
        for config in configs
    ]


@router.post("/config")
async def update_steg_config(
    config_key: str = Form(...),
    config_value: str = Form(...),
    description: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    _: bool = Depends(require_internal_token)
) -> Dict[str, Any]:
    """
    [INTERNAL ONLY] Update steganography configuration setting.

    Common config keys:
    - worker_concurrency: Number of parallel workers
    - max_retry_attempts: Max retries for failed jobs
    - job_timeout_seconds: Timeout per job
    - priority_threshold: Priority level for express queue
    """
    from sqlalchemy import select
    from app.models.db_models import StegConfig
    from datetime import datetime

    # Check if config exists
    result = await db.execute(
        select(StegConfig).where(StegConfig.config_key == config_key)
    )
    config = result.scalar_one_or_none()

    if config:
        # Update existing
        config.config_value = config_value
        if description:
            config.description = description
        config.updated_at = datetime.utcnow()
    else:
        # Create new
        config = StegConfig(
            config_key=config_key,
            config_value=config_value,
            description=description
        )
        db.add(config)

    await db.commit()
    await db.refresh(config)

    logger.info(f"Updated steg config: {config_key} = {config_value}")

    return {
        "config_key": config.config_key,
        "config_value": config.config_value,
        "description": config.description,
        "message": "Configuration updated successfully"
    }
