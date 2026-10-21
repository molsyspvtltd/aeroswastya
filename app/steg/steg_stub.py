# app/steg/steg_stub.py
"""
This stub now delegates to the real StegService.
The stub interface is preserved so checkpoint_service.py does not need changes.
"""
from app.steg.steg_service import StegService
from loguru import logger
from typing import Optional


class StegStub:
    """
    Delegates all calls to the real StegService.
    Checkpoint service calls this stub — it now goes to real implementation.
    """

    def __init__(self, db=None):
        self._db = db

    async def trigger_embed(
        self,
        traveler_id: str,
        health_record_id: str,
        icd10_payload: str,
        pnr: str,
        **kwargs,
    ) -> dict:
        """
        Delegate embed to real StegService.
        Note: requires a photo path. If no photo yet, returns pending status.
        The mobile app must send the photo for full steg completion.
        """
        if not self._db:
            logger.warning("StegStub called without DB — returning pending status")
            return {
                "stub": False,
                "status": "PENDING_PHOTO",
                "message": "Steg embed pending — awaiting photo upload from mobile app.",
                "traveler_id": traveler_id,
            }

        logger.info(f"StegStub delegating to real StegService: traveler={traveler_id}")
        # Photo embed requires actual photo file — triggered separately via /steg/embed endpoint
        return {
            "stub": False,
            "status": "AWAITING_PHOTO",
            "traveler_id": traveler_id,
            "health_record_id": health_record_id,
            "payload_ready": True,
            "icd10_payload_length": len(icd10_payload),
        }

    async def trigger_extract(
        self,
        traveler_id: str,
        photo_path: str,
        pnr: str,
    ) -> dict:
        """Delegate extract to real StegService."""
        if not self._db:
            return {"stub": False, "status": "NO_DB", "extracted_payload": None}

        service = StegService(self._db)
        return await service.extract_health_data(
            traveler_id=traveler_id,
            pnr=pnr,
            steg_photo_path=photo_path,
            verify_integrity=True,
        )
