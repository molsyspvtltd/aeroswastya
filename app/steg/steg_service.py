# app/steg/steg_service.py
"""
Steganography Orchestration Service.

This is the top-level service that wires all steg components together:
  PayloadBuilder → StegCrypto → LSBEngine → PhotoIntegrity → DB

This is what the FastAPI router and checkpoint service call.
All operations are logged to the audit trail.

FULL EMBED FLOW:
1. Receive: traveler_id, pnr, health data fields
2. Build: StegPayload dataclass from health data
3. Sign: PayloadBuilder.build() → signed pipe-delimited string
4. Encrypt+encode: AES-256-GCM encrypt → base64 string
5. Format convert: ensure input photo is PNG
6. Capacity check: verify photo can hold payload
7. Embed: LSBEngine.embed() → steg PNG saved to disk
8. Hash: PhotoIntegrity.compute_hash() → SHA-256 of output
9. DB: Save SteganographyBlob record with photo path + hash
10. Return: steg photo path and metadata

FULL EXTRACT FLOW:
1. Receive: traveler_id, pnr, steg photo path
2. Integrity: verify SHA-256 hash against DB stored value
3. Extract: LSBEngine.extract() → base64 string from LSBs
4. Decrypt+decode: AES-256-GCM decrypt → plaintext payload
5. Parse: PayloadBuilder.parse() → StegPayload dataclass with signature verify
6. Return: fully populated StegPayload with all health data
"""

import os
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.db_models import SteganographyBlob, AuditLog
from app.steg.payload import PayloadBuilder, StegPayload
from app.steg.crypto import StegCrypto
from app.steg.engine import LSBEngine
from app.steg.integrity import PhotoIntegrity
from app.core.config import settings
from app.core.security import compute_row_hash
from loguru import logger
from datetime import datetime, timezone
from typing import Optional


class StegService:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─── EMBED ────────────────────────────────────────────────────────

    async def embed_health_data(
        self,
        traveler_id: str,
        pnr: str,
        health_record_id: str,
        checkpoint_number: int,
        airport_code: str,
        input_photo_path: str,
        icd10_payload_str: str,
        agent_id: Optional[str] = None,
        geo_latitude: Optional[float] = None,
        geo_longitude: Optional[float] = None,
        temperature: float = 0.0,
        heart_rate: int = 0,
        respiration_rate: int = 0,
        weight: float = 0.0,
        swab_result: str = "PENDING",
        status: str = "WATCH",
        icd10_codes: list = None,
    ) -> dict:
        """
        Full embed pipeline: health data → steg photo.

        The icd10_payload_str is the pre-built signed payload from ICD10Service.compress().
        We use it directly as the plaintext to encrypt and embed.

        Args:
            traveler_id: System traveler ID
            pnr: Passenger Name Record
            health_record_id: DB ID of the health record this steg is attached to
            checkpoint_number: 1, 2, or 3
            airport_code: IATA code
            input_photo_path: Path to the traveler's original selfie (any format)
            icd10_payload_str: Pre-built ICD-10 payload string from ICD10Service
            agent_id: ID of agent performing screening
            geo_latitude, geo_longitude: GPS coordinates of checkpoint
            temperature, heart_rate, respiration_rate, weight: Vitals
            swab_result: POS / NEG / PENDING
            status: CLEAR / WATCH / FLAG / QUARANTINE
            icd10_codes: List of active ICD-10 codes

        Returns:
            dict with steg result metadata
        """
        logger.info(
            f"STEG EMBED START: traveler={traveler_id} | cp={checkpoint_number} | "
            f"airport={airport_code} | payload_len={len(icd10_payload_str)}"
        )

        # ── Step 1: Ensure input is PNG ────────────────────────────────
        png_input_path = PhotoIntegrity.ensure_png(input_photo_path)
        meta = PhotoIntegrity.get_photo_metadata(png_input_path)

        logger.debug(
            f"Input photo: {meta['width']}x{meta['height']} | "
            f"capacity={meta['lsb_capacity_kb']}KB"
        )

        # ── Step 2: Encrypt + encode the ICD-10 payload ───────────────
        encrypted_encoded = StegCrypto.encrypt_and_encode(
            plaintext=icd10_payload_str,
            traveler_id=traveler_id,
            pnr=pnr,
            master_secret=settings.STEG_MASTER_SECRET,
        )

        # ── Step 3: Capacity check ─────────────────────────────────────
        capacity = LSBEngine.capacity_check(png_input_path, encrypted_encoded)
        if not capacity["payload_fits"]:
            raise ValueError(
                f"Photo too small for payload. "
                f"Need {capacity['payload_bytes_needed']} bytes, "
                f"photo capacity is {capacity['lsb_capacity_bytes']} bytes. "
                f"Photo dimensions: {meta['width']}x{meta['height']}. "
                "Ask traveler to provide a higher resolution photo."
            )

        logger.debug(f"Capacity: {capacity['usage_percent']}% used")

        # ── Step 4: Define output path ─────────────────────────────────
        output_path = PhotoIntegrity.get_photo_storage_path(traveler_id, checkpoint_number)

        # ── Step 5: Embed into photo ───────────────────────────────────
        result_path, bits_written = LSBEngine.embed(
            image_path=png_input_path,
            payload=encrypted_encoded,
            output_path=output_path,
        )

        # ── Step 6: Compute integrity hash of output ───────────────────
        output_hash = PhotoIntegrity.compute_hash(result_path)

        # ── Step 7: Save SteganographyBlob to database ─────────────────
        blob = SteganographyBlob(
            traveler_id=traveler_id,
            health_record_id=health_record_id,
            checkpoint_number=checkpoint_number,
            photo_path=result_path,
            photo_hash=output_hash,
            steg_version="1.0",
            payload_length_bytes=len(encrypted_encoded),
            is_valid=True,
        )
        self.db.add(blob)
        await self.db.flush()

        # ── Step 8: Audit log ──────────────────────────────────────────
        await self._audit(
            action="STEG_EMBED",
            actor_id=agent_id or traveler_id,
            resource_id=str(blob.id),
            metadata={
                "traveler_id": traveler_id,
                "checkpoint": checkpoint_number,
                "airport": airport_code,
                "payload_bytes": len(encrypted_encoded),
                "bits_written": bits_written,
                "output_hash": output_hash[:16] + "...",
            },
        )

        logger.info(
            f"STEG EMBED COMPLETE: traveler={traveler_id} | cp={checkpoint_number} | "
            f"output={Path(result_path).name} | hash={output_hash[:16]}..."
        )

        return {
            "success": True,
            "steg_blob_id": str(blob.id),
            "photo_path": result_path,
            "photo_hash": output_hash,
            "payload_bytes": len(encrypted_encoded),
            "bits_written": bits_written,
            "capacity_usage_percent": capacity["usage_percent"],
        }

    # ─── EXTRACT ──────────────────────────────────────────────────────

    async def extract_health_data(
        self,
        traveler_id: str,
        pnr: str,
        steg_photo_path: str,
        verify_integrity: bool = True,
    ) -> dict:
        """
        Full extract pipeline: steg photo → decrypted health data.

        Args:
            traveler_id: Unique traveler system ID
            pnr: Passenger Name Record (used for key derivation)
            steg_photo_path: Path to the steg photo on disk
            verify_integrity: If True, verify SHA-256 hash against DB before extracting

        Returns:
            dict with:
                - payload: StegPayload dataclass as dict
                - integrity_verified: bool
                - extraction_metadata: dict with timing and size info

        Raises:
            ValueError: Hash mismatch (tampered photo) or extraction failure
            FileNotFoundError: Photo not found
        """
        logger.info(
            f"STEG EXTRACT START: traveler={traveler_id} | "
            f"photo={Path(steg_photo_path).name}"
        )

        # ── Step 1: Integrity verification ────────────────────────────
        integrity_verified = False
        if verify_integrity:
            # Fetch stored hash from database
            result = await self.db.execute(
                select(SteganographyBlob).where(
                    SteganographyBlob.traveler_id == traveler_id,
                    SteganographyBlob.photo_path == steg_photo_path,
                )
            )
            blob = result.scalar_one_or_none()

            if blob:
                is_valid, message = PhotoIntegrity.verify_hash(
                    steg_photo_path,
                    blob.photo_hash,
                )
                if not is_valid:
                    # Mark blob as invalid in DB
                    blob.is_valid = False
                    await self.db.flush()

                    await self._audit(
                        action="STEG_TAMPER_DETECTED",
                        actor_id=traveler_id,
                        resource_id=str(blob.id),
                        metadata={"photo_path": steg_photo_path, "message": message},
                        success=False,
                    )
                    raise ValueError(
                        f"SECURITY ALERT: Photo integrity check FAILED. {message} "
                        "This photo may have been tampered with. Rejecting extraction."
                    )
                integrity_verified = True
                logger.info(f"Integrity check PASSED: {Path(steg_photo_path).name}")
            else:
                logger.warning(
                    f"No SteganographyBlob found for path={steg_photo_path}. "
                    "Proceeding without integrity check."
                )

        # ── Step 2: LSB extraction ─────────────────────────────────────
        encrypted_encoded = LSBEngine.extract(steg_photo_path)

        # ── Step 3: Decrypt and decode ────────────────────────────────
        decrypted_payload_str = StegCrypto.decode_and_decrypt(
            encoded=encrypted_encoded,
            traveler_id=traveler_id,
            pnr=pnr,
            master_secret=settings.STEG_MASTER_SECRET,
        )

        # ── Step 4: Parse and verify payload signature ─────────────────
        steg_payload = PayloadBuilder.parse(
            payload_str=decrypted_payload_str,
            master_secret=settings.STEG_MASTER_SECRET,
        )

        # ── Step 5: Audit log ──────────────────────────────────────────
        await self._audit(
            action="STEG_EXTRACT",
            actor_id=traveler_id,
            resource_id=steg_photo_path,
            metadata={
                "traveler_id": traveler_id,
                "checkpoint": steg_payload.checkpoint_number,
                "airport": steg_payload.airport_code,
                "integrity_verified": integrity_verified,
                "payload_bytes": len(encrypted_encoded),
            },
        )

        logger.info(
            f"STEG EXTRACT COMPLETE: traveler={traveler_id} | "
            f"cp={steg_payload.checkpoint_number} | airport={steg_payload.airport_code} | "
            f"temp={steg_payload.temperature}°C | integrity={integrity_verified}"
        )

        return {
            "success": True,
            "payload": PayloadBuilder.to_dict(steg_payload),
            "integrity_verified": integrity_verified,
            "icd10_codes": steg_payload.icd10_codes,
            "vitals": {
                "temperature": steg_payload.temperature,
                "heart_rate": steg_payload.heart_rate,
                "respiration_rate": steg_payload.respiration_rate,
                "weight": steg_payload.weight,
            },
            "swab_result": steg_payload.swab_result,
            "status": steg_payload.status,
            "checkpoint_number": steg_payload.checkpoint_number,
            "airport_code": steg_payload.airport_code,
        }

    # ─── Audit helper ─────────────────────────────────────────────────

    async def _audit(
        self,
        action: str,
        actor_id: str,
        resource_id: str,
        metadata: dict = None,
        success: bool = True,
    ):
        log = AuditLog(
            actor_id=actor_id,
            actor_role="STEG_ENGINE",
            action=action,
            resource_type="SteganographyBlob",
            resource_id=resource_id,
            metadata=metadata,
            success=success,
            row_hash=compute_row_hash({
                "action": action,
                "actor": actor_id,
                "resource": resource_id,
                "ts": str(datetime.now(timezone.utc)),
            }),
        )
        self.db.add(log)
