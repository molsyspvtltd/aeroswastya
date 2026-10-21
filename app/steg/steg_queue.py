"""
Steganography Redis Queue System
Background job processing for embed/extract operations
"""
import redis.asyncio as redis
import json
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.models.db_models import StegJob, StegJobStatus
from app.core.config import settings

logger = logging.getLogger(__name__)


class StegQueue:
    """
    Redis-backed queue for steganography jobs

    Architecture:
    - Redis List: Job queue (FIFO)
    - Redis Hash: Job metadata (fast lookup)
    - PostgreSQL: Persistent job records

    Workflow:
    1. Client submits job -> Redis queue + DB record
    2. Worker polls queue -> picks job
    3. Worker processes -> updates DB status
    4. Client polls /status/{job_id} -> reads from DB
    """

    QUEUE_KEY = "steg:queue"
    PRIORITY_QUEUE_KEY = "steg:priority_queue"
    JOB_METADATA_PREFIX = "steg:job:"

    def __init__(self, redis_conn: redis.Redis, db: AsyncSession):
        self.redis = redis_conn
        self.db = db

    async def enqueue_job(
        self,
        job_type: str,
        traveler_id: Optional[int] = None,
        health_record_id: Optional[int] = None,
        payload: Optional[str] = None,
        image_url: Optional[str] = None,
        priority: int = 5
    ) -> str:
        """
        Add job to queue

        Args:
            job_type: "EMBED" or "EXTRACT"
            traveler_id: Traveler ID (for embed)
            health_record_id: Health record ID (for embed)
            payload: Data to embed (for embed jobs)
            image_url: Image path (for extract jobs)
            priority: 1-10, higher = more urgent

        Returns:
            job_id: UUID for tracking
        """
        # Generate job ID
        job_id = str(uuid.uuid4())

        # Create DB record
        job = StegJob(
            job_id=job_id,
            job_type=job_type,
            status=StegJobStatus.PENDING,
            traveler_id=traveler_id,
            health_record_id=health_record_id,
            payload=payload,
            image_url=image_url,
            priority=priority
        )

        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)

        # Add to Redis queue
        job_data = {
            "job_id": job_id,
            "job_type": job_type,
            "traveler_id": traveler_id,
            "health_record_id": health_record_id,
            "payload": payload,
            "image_url": image_url,
            "priority": priority,
            "created_at": datetime.utcnow().isoformat()
        }

        # Store metadata in Redis hash
        await self.redis.hset(
            f"{self.JOB_METADATA_PREFIX}{job_id}",
            mapping={k: json.dumps(v) for k, v in job_data.items()}
        )

        # Add to queue (priority-based)
        if priority >= 8:
            # High priority -> priority queue
            await self.redis.lpush(self.PRIORITY_QUEUE_KEY, job_id)
        else:
            # Normal priority -> regular queue
            await self.redis.lpush(self.QUEUE_KEY, job_id)

        logger.info(f"Enqueued steg job {job_id} (type={job_type}, priority={priority})")

        return job_id

    async def dequeue_job(self) -> Optional[Dict[str, Any]]:
        """
        Get next job from queue (worker calls this)

        Returns:
            Job data dict or None if queue empty
        """
        # Check priority queue first
        job_id = await self.redis.rpop(self.PRIORITY_QUEUE_KEY)

        if not job_id:
            # Check regular queue
            job_id = await self.redis.rpop(self.QUEUE_KEY)

        if not job_id:
            return None

        job_id = job_id.decode('utf-8')

        # Get metadata from Redis
        job_data = await self.redis.hgetall(f"{self.JOB_METADATA_PREFIX}{job_id}")

        if not job_data:
            logger.error(f"Job {job_id} metadata not found in Redis")
            return None

        # Parse metadata
        job_dict = {k.decode('utf-8'): json.loads(v.decode('utf-8')) for k, v in job_data.items()}

        # Update DB status to PROCESSING
        result = await self.db.execute(
            select(StegJob).where(StegJob.job_id == job_id)
        )
        job = result.scalar_one_or_none()

        if job:
            job.status = StegJobStatus.PROCESSING
            job.started_at = datetime.utcnow()
            job.attempts += 1
            await self.db.commit()

        logger.info(f"Dequeued steg job {job_id}")

        return job_dict

    async def complete_job(
        self,
        job_id: str,
        success: bool,
        output_image_url: Optional[str] = None,
        extracted_data: Optional[str] = None,
        integrity_verified: bool = False,
        error_message: Optional[str] = None
    ):
        """
        Mark job as completed or failed

        Args:
            job_id: Job UUID
            success: True if completed, False if failed
            output_image_url: Path to stego image (for embed)
            extracted_data: Extracted payload (for extract)
            integrity_verified: Integrity check passed
            error_message: Error details if failed
        """
        # Get job from DB
        result = await self.db.execute(
            select(StegJob).where(StegJob.job_id == job_id)
        )
        job = result.scalar_one_or_none()

        if not job:
            logger.error(f"Job {job_id} not found in database")
            return

        # Update job
        job.status = StegJobStatus.COMPLETED if success else StegJobStatus.FAILED
        job.completed_at = datetime.utcnow()
        job.output_image_url = output_image_url
        job.extracted_data = extracted_data
        job.integrity_verified = integrity_verified
        job.error_message = error_message

        await self.db.commit()

        # Retry logic if failed
        if not success and job.attempts < job.max_attempts:
            logger.warning(f"Job {job_id} failed, attempt {job.attempts}/{job.max_attempts}. Re-queuing...")
            # Re-queue with lower priority
            await self.redis.lpush(self.QUEUE_KEY, job_id)
            job.status = StegJobStatus.PENDING
            await self.db.commit()
        else:
            # Clean up Redis metadata
            await self.redis.delete(f"{self.JOB_METADATA_PREFIX}{job_id}")

        logger.info(f"Completed steg job {job_id} (success={success})")

    async def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get job status (for client polling)

        Returns:
            Job status dict with progress info
        """
        result = await self.db.execute(
            select(StegJob).where(StegJob.job_id == job_id)
        )
        job = result.scalar_one_or_none()

        if not job:
            return None

        return {
            "job_id": job.job_id,
            "job_type": job.job_type,
            "status": job.status.value,
            "progress": self._calculate_progress(job),
            "traveler_id": job.traveler_id,
            "health_record_id": job.health_record_id,
            "output_image_url": job.output_image_url,
            "extracted_data": job.extracted_data,
            "integrity_verified": job.integrity_verified,
            "error_message": job.error_message,
            "attempts": job.attempts,
            "max_attempts": job.max_attempts,
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None
        }

    def _calculate_progress(self, job: StegJob) -> int:
        """Calculate job progress percentage"""
        if job.status == StegJobStatus.PENDING:
            return 0
        elif job.status == StegJobStatus.PROCESSING:
            return 50
        elif job.status == StegJobStatus.COMPLETED:
            return 100
        elif job.status == StegJobStatus.FAILED:
            return 0
        return 0

    async def get_queue_stats(self) -> Dict[str, Any]:
        """
        Get queue statistics (for monitoring)

        Returns:
            Stats dict with queue lengths and job counts
        """
        # Queue lengths
        priority_queue_len = await self.redis.llen(self.PRIORITY_QUEUE_KEY)
        regular_queue_len = await self.redis.llen(self.QUEUE_KEY)

        # Job counts from DB
        from sqlalchemy import func

        pending_count = await self.db.scalar(
            select(func.count(StegJob.id)).where(StegJob.status == StegJobStatus.PENDING)
        )
        processing_count = await self.db.scalar(
            select(func.count(StegJob.id)).where(StegJob.status == StegJobStatus.PROCESSING)
        )
        completed_count = await self.db.scalar(
            select(func.count(StegJob.id)).where(StegJob.status == StegJobStatus.COMPLETED)
        )
        failed_count = await self.db.scalar(
            select(func.count(StegJob.id)).where(StegJob.status == StegJobStatus.FAILED)
        )

        return {
            "queue_lengths": {
                "priority": priority_queue_len,
                "regular": regular_queue_len,
                "total": priority_queue_len + regular_queue_len
            },
            "job_counts": {
                "pending": pending_count or 0,
                "processing": processing_count or 0,
                "completed": completed_count or 0,
                "failed": failed_count or 0
            }
        }
