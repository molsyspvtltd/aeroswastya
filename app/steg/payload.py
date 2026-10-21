# app/steg/payload.py
"""
Steganography Payload Format Module.

Defines the exact format, field names, and validation rules for the
ICD-10 health data payload that gets encrypted and hidden in photos.

Payload format (pipe-delimited key:value pairs):
VERSION:1|CP:2|PNR:AI302|UID:TRV-8821|GEO:1.286,36.817|AIRPORT:NBO
|TS:1718000000|ICD:A98.4,R50.9|VITALS:T:38.7,HR:102,RR:18,W:68.0
|SWAB:NEG|STATUS:WATCH|AGENT:AGT-042|SIG:a3f8d9e1b2c4f5a6

Total size: approximately 300-500 bytes for a typical record.
A 3MP PNG photo can carry up to 1.1MB of LSB payload. We are well within limits.
"""

import hashlib
import hmac
import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from loguru import logger

# Current payload schema version
PAYLOAD_VERSION = "1"

# Field separator
FIELD_SEP = "|"

# Key-value separator
KV_SEP = ":"

# VITALS sub-field separator
VITALS_SEP = ","

# ICD codes separator
ICD_SEP = ","


@dataclass
class StegPayload:
    """
    Structured representation of all data embedded in a steg photo.
    Each instance represents one checkpoint's health screening data.
    """
    # Identity
    version: str = PAYLOAD_VERSION
    checkpoint_number: int = 1              # 1, 2, or 3
    pnr: str = ""                           # Passenger Name Record
    traveler_uid: str = ""                  # System traveler ID

    # Location
    geo_latitude: Optional[float] = None
    geo_longitude: Optional[float] = None
    airport_code: str = ""                  # IATA code: NBO, DXB, BLR

    # Timing
    timestamp: int = 0                      # Unix timestamp of screening

    # ICD-10
    icd10_codes: List[str] = field(default_factory=list)

    # Vitals
    temperature: float = 0.0               # Celsius
    heart_rate: int = 0                    # bpm
    respiration_rate: int = 0              # breaths/min
    weight: float = 0.0                    # kg

    # Results
    swab_result: str = "PENDING"           # POS / NEG / PENDING
    status: str = "WATCH"                  # CLEAR / WATCH / FLAG / QUARANTINE

    # Audit
    agent_id: str = "SYSTEM"


class PayloadBuilder:
    """
    Builds and parses the steg payload string.
    The payload string is what gets encrypted and hidden in the photo.
    """

    @staticmethod
    def build(p: StegPayload, master_secret: str) -> str:
        """
        Build a signed payload string from a StegPayload dataclass.
        The signature is computed AFTER all other fields are assembled.
        The signature field is always last.

        Args:
            p: StegPayload with all health data fields populated
            master_secret: The MASTER_STEG_SECRET from environment variables

        Returns:
            Signed pipe-delimited payload string ready for encryption
        """
        # Validate required fields
        if not p.pnr:
            raise ValueError("PNR is required for payload building")
        if not p.traveler_uid:
            raise ValueError("traveler_uid is required for payload building")
        if not p.airport_code:
            raise ValueError("airport_code is required for payload building")

        # Set timestamp if not provided
        if p.timestamp == 0:
            p.timestamp = int(time.time())

        # Build geo string
        geo = (
            f"{p.geo_latitude:.4f},{p.geo_longitude:.4f}"
            if p.geo_latitude is not None and p.geo_longitude is not None
            else "0.0000,0.0000"
        )

        # Build ICD codes string
        icd_str = ICD_SEP.join(p.icd10_codes) if p.icd10_codes else ""

        # Build vitals string
        vitals = (
            f"T:{p.temperature:.1f}"
            f"{VITALS_SEP}HR:{p.heart_rate}"
            f"{VITALS_SEP}RR:{p.respiration_rate}"
            f"{VITALS_SEP}W:{p.weight:.1f}"
        )

        # Assemble body (no signature yet)
        body_parts = [
            f"VERSION{KV_SEP}{p.version}",
            f"CP{KV_SEP}{p.checkpoint_number}",
            f"PNR{KV_SEP}{p.pnr}",
            f"UID{KV_SEP}{p.traveler_uid}",
            f"GEO{KV_SEP}{geo}",
            f"AIRPORT{KV_SEP}{p.airport_code}",
            f"TS{KV_SEP}{p.timestamp}",
            f"ICD{KV_SEP}{icd_str}",
            f"VITALS{KV_SEP}{vitals}",
            f"SWAB{KV_SEP}{p.swab_result}",
            f"STATUS{KV_SEP}{p.status}",
            f"AGENT{KV_SEP}{p.agent_id}",
        ]

        body = FIELD_SEP.join(body_parts)

        # Compute HMAC-SHA256 signature over the body
        sig = PayloadBuilder._sign(body, master_secret)

        # Append signature as last field
        signed_payload = f"{body}{FIELD_SEP}SIG{KV_SEP}{sig}"

        logger.debug(
            f"Payload built: {len(signed_payload)} bytes | "
            f"pnr={p.pnr} | cp={p.checkpoint_number} | airport={p.airport_code}"
        )
        return signed_payload

    @staticmethod
    def parse(payload_str: str, master_secret: str) -> StegPayload:
        """
        Parse a payload string back into a StegPayload dataclass.
        Verifies the HMAC signature before returning any data.
        If the signature is invalid, raises ValueError — data may be tampered.

        Args:
            payload_str: The raw decrypted payload string
            master_secret: The MASTER_STEG_SECRET from environment variables

        Returns:
            Populated StegPayload dataclass

        Raises:
            ValueError: If signature verification fails or payload is malformed
        """
        if not payload_str or not payload_str.strip():
            raise ValueError("Payload string is empty")

        try:
            # Split into key-value pairs
            fields: Dict[str, str] = {}
            for segment in payload_str.split(FIELD_SEP):
                segment = segment.strip()
                if KV_SEP in segment:
                    key, _, value = segment.partition(KV_SEP)
                    fields[key.strip()] = value.strip()

            # Extract and verify signature
            received_sig = fields.pop("SIG", None)
            if not received_sig:
                raise ValueError("Payload missing signature field (SIG)")

            # Reconstruct body without SIG for verification
            body_parts = [
                f"{k}{KV_SEP}{v}" for k, v in fields.items()
            ]
            body = FIELD_SEP.join(body_parts)
            expected_sig = PayloadBuilder._sign(body, master_secret)

            if not hmac.compare_digest(received_sig, expected_sig):
                logger.error("Payload signature verification FAILED — possible tampering")
                raise ValueError(
                    "Payload signature verification failed. "
                    "Data may have been tampered with or wrong decryption key used."
                )

            # Parse vitals sub-fields
            vitals_str = fields.get("VITALS", "")
            vitals: Dict[str, str] = {}
            for item in vitals_str.split(VITALS_SEP):
                if ":" in item:
                    k, v = item.split(":", 1)
                    vitals[k] = v

            # Parse ICD codes
            icd_str = fields.get("ICD", "")
            icd_codes = [c.strip() for c in icd_str.split(ICD_SEP) if c.strip()]

            # Parse geo
            geo_str = fields.get("GEO", "0.0000,0.0000")
            geo_parts = geo_str.split(",")
            try:
                lat = float(geo_parts[0]) if len(geo_parts) > 0 else None
                lon = float(geo_parts[1]) if len(geo_parts) > 1 else None
            except ValueError:
                lat, lon = None, None

            payload = StegPayload(
                version=fields.get("VERSION", PAYLOAD_VERSION),
                checkpoint_number=int(fields.get("CP", 0)),
                pnr=fields.get("PNR", ""),
                traveler_uid=fields.get("UID", ""),
                geo_latitude=lat,
                geo_longitude=lon,
                airport_code=fields.get("AIRPORT", ""),
                timestamp=int(fields.get("TS", 0)),
                icd10_codes=icd_codes,
                temperature=float(vitals.get("T", 0)),
                heart_rate=int(vitals.get("HR", 0)),
                respiration_rate=int(vitals.get("RR", 0)),
                weight=float(vitals.get("W", 0)),
                swab_result=fields.get("SWAB", "PENDING"),
                status=fields.get("STATUS", "WATCH"),
                agent_id=fields.get("AGENT", "SYSTEM"),
            )

            logger.debug(
                f"Payload parsed: pnr={payload.pnr} | cp={payload.checkpoint_number} | "
                f"airport={payload.airport_code} | sig=VALID"
            )
            return payload

        except ValueError:
            raise
        except Exception as e:
            raise ValueError(f"Payload parsing failed: {e}")

    @staticmethod
    def to_dict(p: StegPayload) -> Dict[str, Any]:
        """Convert a StegPayload to a plain dict for API responses."""
        return {
            "version": p.version,
            "checkpoint_number": p.checkpoint_number,
            "pnr": p.pnr,
            "traveler_uid": p.traveler_uid,
            "geo_latitude": p.geo_latitude,
            "geo_longitude": p.geo_longitude,
            "airport_code": p.airport_code,
            "timestamp": p.timestamp,
            "icd10_codes": p.icd10_codes,
            "temperature": p.temperature,
            "heart_rate": p.heart_rate,
            "respiration_rate": p.respiration_rate,
            "weight": p.weight,
            "swab_result": p.swab_result,
            "status": p.status,
            "agent_id": p.agent_id,
        }

    @staticmethod
    def _sign(body: str, master_secret: str) -> str:
        """
        Compute HMAC-SHA256 signature of the payload body.
        Returns first 32 hex characters (16 bytes) for space efficiency.
        The full HMAC would be 64 chars — 32 is sufficient for tamper detection
        while keeping payload size small.
        """
        key = master_secret.encode("utf-8")
        msg = body.encode("utf-8")
        h = hmac.new(key, msg, hashlib.sha256)
        return h.hexdigest()[:32]
