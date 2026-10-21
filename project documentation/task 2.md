
# Aerosheild Sentinel — Steganography Module Build Instructions
## Task 2 of 5 — YOUR IP — NEVER SHARE THIS FILE

---

> **READ THIS FIRST — AGENT INSTRUCTIONS**
>
> You are building the complete Steganography Security Module for AeroHealth Sentinel.
> This is the most sensitive and proprietary component of the entire system.
> It is the core intellectual property of the lead developer and must NEVER be
> shared with interns, contractors, or third parties.
>
> This module does one thing with absolute perfection:
> It hides a traveler's complete encrypted medical history inside a selfie photograph.
> The photo looks completely normal. The data is invisible. It is also encrypted.
> Breaking in requires both knowing the data exists AND having the master secret key.
>
> RULES FOR THIS AGENT SESSION:
> - Execute every step in exact order listed.
> - All code goes inside the existing `backend/` venv — no new environment.
> - All files go inside `backend/app/steg/` — this replaces the stub file.
> - All functions must match the exact signatures specified — checkpoint_service.py calls them by name.
> - Do not use any library not listed here.
> - This module has ZERO external API calls. It is entirely self-contained.
> - Every function must have full docstrings and type hints.
> - After every section, run the verification command before proceeding.

---

## MODULE OVERVIEW

### What This Module Does

A traveler named James arrives at Nairobi Airport. An agent screens his health.
Temperature: 38.7°C. Heart rate: 102bpm. ICD-10 codes: A98.4, R50.9, R53.83.

That data — compressed to 400 bytes using ICD-10 shorthand — is:
1. Encrypted using AES-256-GCM (military-grade encryption)
2. Signed with HMAC-SHA256 (tamper detection)
3. Hidden inside James's selfie photo using LSB steganography

James boards his flight to Dubai. His photo sits on his phone.
It looks like a normal selfie. Dubai airport has NO idea what's inside it.

When the Dubai agent scans James's QR code:
1. James's photo is sent to the extraction endpoint (internal only)
2. The hidden bits are read from the photo
3. The ciphertext is decrypted using a key derived from James's ID + PNR + master secret
4. The health data from Nairobi appears: full timeline, all vitals, all ICD-10 codes
5. Dubai adds new readings. Re-encrypts. New photo issued.

Bangalore receives the photo. Opens the full 3-checkpoint health timeline.
Makes the final decision: CLEARED or QUARANTINE.

This is the system. This module makes it work.

---

### Architecture Diagram

```
TRAVELER PHOTO (PNG)
        │
        ▼
┌───────────────────────────────────────────┐
│           EMBED FLOW                       │
│                                           │
│  ICD-10 Payload String (400 bytes)        │
│         │                                 │
│         ▼                                 │
│  HMAC-SHA256 Sign (16-byte sig appended)  │
│         │                                 │
│         ▼                                 │
│  AES-256-GCM Encrypt                     │
│  Key = HMAC(traveler_id+pnr+master)      │
│  IV  = random 12 bytes (prepended)        │
│         │                                 │
│         ▼                                 │
│  Base64 Encode → binary string            │
│         │                                 │
│         ▼                                 │
│  Prepend 4-byte length header             │
│         │                                 │
│         ▼                                 │
│  LSB Write into PNG pixels                │
│  (R,G,B channels, 1 bit each)            │
│         │                                 │
│         ▼                                 │
│  SHA-256 hash of output PNG → stored DB  │
│         │                                 │
│         ▼                                 │
│  STEG PHOTO (looks identical)            │
└───────────────────────────────────────────┘

EXTRACT FLOW = exact reverse of above
```

---

### File Structure to Create

All files go inside `backend/app/steg/`. This replaces the stub completely.

```
backend/app/steg/
├── __init__.py                ← Export public interface
├── engine.py                  ← Core LSB steganography (embed + extract)
├── crypto.py                  ← AES-256-GCM encryption + HMAC key derivation
├── integrity.py               ← SHA-256 photo hash + tamper verification
├── payload.py                 ← Payload format builder + parser
├── steg_service.py            ← Orchestration service (called by checkpoint)
├── steg_router.py             ← FastAPI router (INTERNAL ONLY endpoints)
└── tests/
    ├── __init__.py
    ├── test_engine.py
    ├── test_crypto.py
    ├── test_integrity.py
    ├── test_payload.py
    └── test_steg_service.py
```

---

## SECTION 1 — PACKAGE INSTALLATION

All packages go into the existing backend venv. Run inside `backend/` with venv activated.

```bash
cd backend
source venv/bin/activate

pip install \
  stegano==0.9.9 \
  Pillow==10.3.0 \
  cryptography==42.0.7

# Verify
python -c "
from stegano import lsb
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes, hmac as crypto_hmac
print('ALL STEG PACKAGES OK')
"
```

Expected output: `ALL STEG PACKAGES OK`

---

## SECTION 2 — PAYLOAD FORMAT MODULE

### Step 2.1 — Create `app/steg/payload.py`

This file defines the exact format of the data that gets hidden in photos.
The format is a pipe-delimited string. Every field has a fixed key name.
The format is versioned so future changes can be handled gracefully.

```python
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
```

---

## SECTION 3 — CRYPTOGRAPHY MODULE

### Step 3.1 — Create `app/steg/crypto.py`

```python
# app/steg/crypto.py
"""
Cryptography Module for AeroHealth Steganography.

Implements:
1. AES-256-GCM authenticated encryption of the ICD-10 payload
2. HMAC-SHA256 based key derivation (no key is ever stored)
3. Base64 encoding for binary-safe embedding

SECURITY DESIGN:
- The AES key is NEVER stored anywhere (not in DB, not in Redis, not in logs)
- The key is derived fresh every time from: traveler_id + PNR + MASTER_STEG_SECRET
- This means: losing the master secret = permanently losing all encrypted data
- The master secret must be kept in environment variables and backed up securely
- IV (Initialization Vector) is random 12 bytes, prepended to ciphertext
- GCM mode provides both encryption AND authentication (AEAD)
  → If anyone flips even 1 bit in the ciphertext, decryption FAILS
  → This is a second layer of tamper detection on top of the HMAC payload signature
"""

import os
import base64
import hashlib
import hmac
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.backends import default_backend
from loguru import logger
from typing import Tuple


# AES-GCM parameters
AES_KEY_LENGTH = 32        # 256 bits
GCM_IV_LENGTH = 12         # 96 bits — standard for AES-GCM
GCM_TAG_LENGTH = 16        # 128-bit authentication tag (built into AESGCM)

# HKDF info string (context binding)
HKDF_INFO = b"AeroHealth-Sentinel-Steg-v1"


class StegCrypto:
    """
    Handles all cryptographic operations for the steganography module.
    """

    # ─── Key Derivation ───────────────────────────────────────────────

    @staticmethod
    def derive_key(traveler_id: str, pnr: str, master_secret: str) -> bytes:
        """
        Derive a unique AES-256 key for a specific traveler + flight combination.

        The key derivation process:
        1. Compute HMAC-SHA256(master_secret, traveler_id + ":" + pnr)
           → This produces a 32-byte pseudorandom key material
        2. Run through HKDF (HMAC-based Key Derivation Function)
           → Extracts exactly 32 bytes of cryptographically strong key material
           → Binds the key to the HKDF_INFO context string

        WHY THIS DESIGN:
        - Every traveler on every flight gets a UNIQUE encryption key
        - The key is deterministic: same inputs always produce same key
        - This allows re-derivation at any future checkpoint without key storage
        - The master_secret is the only long-term secret that needs protecting
        - Compromise of one traveler's PNR + ID does NOT compromise other travelers

        Args:
            traveler_id: Unique traveler system ID (e.g., "TRV-8821")
            pnr: Passenger Name Record (e.g., "AI302")
            master_secret: MASTER_STEG_SECRET from environment variables

        Returns:
            32-byte AES-256 key (bytes)

        Raises:
            ValueError: If any input is empty
        """
        if not traveler_id or not pnr or not master_secret:
            raise ValueError("traveler_id, pnr, and master_secret are all required for key derivation")

        # Step 1: HMAC-SHA256 to produce key material
        key_material_input = f"{traveler_id}:{pnr}".encode("utf-8")
        secret_bytes = master_secret.encode("utf-8")

        initial_key_material = hmac.new(
            secret_bytes,
            key_material_input,
            hashlib.sha256
        ).digest()  # 32 bytes

        # Step 2: HKDF expand for proper key derivation
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=AES_KEY_LENGTH,
            salt=None,
            info=HKDF_INFO,
            backend=default_backend(),
        )
        derived_key = hkdf.derive(initial_key_material)

        logger.debug(
            f"Key derived for traveler={traveler_id[:8]}... | pnr={pnr} | "
            f"key_hash={hashlib.sha256(derived_key).hexdigest()[:8]}..."
        )
        return derived_key

    # ─── Encryption ───────────────────────────────────────────────────

    @staticmethod
    def encrypt(plaintext: str, key: bytes) -> bytes:
        """
        Encrypt a plaintext string using AES-256-GCM.

        Process:
        1. Generate random 12-byte IV (never reuse IVs with same key)
        2. Encrypt plaintext using AESGCM (includes authentication tag)
        3. Prepend IV to ciphertext: output = IV (12 bytes) + ciphertext + tag (16 bytes)

        Why AES-GCM:
        - Authenticated Encryption with Associated Data (AEAD)
        - Provides both confidentiality (can't read it) AND integrity (can't modify it)
        - Any modification to the ciphertext causes decryption to fail with an error
        - GCM mode is parallelizable and very fast
        - IV of 12 bytes is the standard recommended size for GCM

        Args:
            plaintext: The ICD-10 payload string to encrypt
            key: 32-byte AES-256 key from derive_key()

        Returns:
            bytes: IV (12 bytes) + encrypted ciphertext + GCM tag
        """
        if not plaintext:
            raise ValueError("Cannot encrypt empty plaintext")
        if len(key) != AES_KEY_LENGTH:
            raise ValueError(f"Key must be {AES_KEY_LENGTH} bytes. Got {len(key)} bytes.")

        # Generate fresh random IV for every encryption
        iv = os.urandom(GCM_IV_LENGTH)

        # Encrypt using AES-256-GCM
        aesgcm = AESGCM(key)
        ciphertext_with_tag = aesgcm.encrypt(iv, plaintext.encode("utf-8"), None)

        # Prepend IV to output
        output = iv + ciphertext_with_tag

        logger.debug(
            f"Encrypted: plaintext={len(plaintext)} bytes → "
            f"ciphertext={len(output)} bytes "
            f"(IV={GCM_IV_LENGTH} + cipher+tag={len(ciphertext_with_tag)})"
        )
        return output

    # ─── Decryption ───────────────────────────────────────────────────

    @staticmethod
    def decrypt(ciphertext_with_iv: bytes, key: bytes) -> str:
        """
        Decrypt AES-256-GCM ciphertext back to plaintext string.

        Process:
        1. Split: first 12 bytes = IV, rest = ciphertext + GCM tag
        2. Decrypt and verify authentication tag
        3. Return decoded UTF-8 string

        The GCM tag verification is automatic and happens inside AESGCM.decrypt().
        If the ciphertext or tag has been modified, cryptography.exceptions.InvalidTag
        is raised. This is a cryptographic guarantee of integrity.

        Args:
            ciphertext_with_iv: bytes from encrypt() — IV prepended
            key: 32-byte AES-256 key from derive_key()

        Returns:
            str: Decrypted plaintext string

        Raises:
            ValueError: If ciphertext is too short to contain IV
            cryptography.exceptions.InvalidTag: If authentication fails (tampered data)
        """
        if len(ciphertext_with_iv) <= GCM_IV_LENGTH:
            raise ValueError(
                f"Ciphertext too short: {len(ciphertext_with_iv)} bytes. "
                f"Minimum is {GCM_IV_LENGTH + 1} bytes (IV + at least 1 byte)."
            )
        if len(key) != AES_KEY_LENGTH:
            raise ValueError(f"Key must be {AES_KEY_LENGTH} bytes. Got {len(key)} bytes.")

        # Split IV from ciphertext
        iv = ciphertext_with_iv[:GCM_IV_LENGTH]
        ciphertext_with_tag = ciphertext_with_iv[GCM_IV_LENGTH:]

        # Decrypt (raises InvalidTag if authentication fails)
        aesgcm = AESGCM(key)
        plaintext_bytes = aesgcm.decrypt(iv, ciphertext_with_tag, None)

        plaintext = plaintext_bytes.decode("utf-8")
        logger.debug(f"Decrypted: ciphertext={len(ciphertext_with_iv)} bytes → plaintext={len(plaintext)} bytes")
        return plaintext

    # ─── Base64 Encoding ──────────────────────────────────────────────

    @staticmethod
    def to_base64(data: bytes) -> str:
        """
        Base64-encode binary data to a URL-safe ASCII string.
        Required before LSB embedding because LSB works with text/bytes
        and we need a consistent, compact representation.
        URL-safe Base64 avoids + and / characters which could cause issues.
        """
        return base64.urlsafe_b64encode(data).decode("ascii")

    @staticmethod
    def from_base64(data: str) -> bytes:
        """Decode URL-safe Base64 string back to bytes."""
        # Add padding if needed (base64 requires length divisible by 4)
        padded = data + "=" * (4 - len(data) % 4) if len(data) % 4 else data
        return base64.urlsafe_b64decode(padded)

    # ─── Full encrypt+encode pipeline ─────────────────────────────────

    @staticmethod
    def encrypt_and_encode(
        plaintext: str,
        traveler_id: str,
        pnr: str,
        master_secret: str,
    ) -> str:
        """
        Full pipeline: plaintext → derive key → encrypt → base64 encode.
        Returns a Base64 string ready for LSB embedding.

        Args:
            plaintext: ICD-10 payload string
            traveler_id: Unique traveler ID
            pnr: Passenger Name Record
            master_secret: MASTER_STEG_SECRET from environment

        Returns:
            Base64-encoded encrypted string
        """
        key = StegCrypto.derive_key(traveler_id, pnr, master_secret)
        ciphertext = StegCrypto.encrypt(plaintext, key)
        encoded = StegCrypto.to_base64(ciphertext)
        logger.debug(f"Encrypt+encode pipeline: {len(plaintext)} → {len(encoded)} chars")
        return encoded

    @staticmethod
    def decode_and_decrypt(
        encoded: str,
        traveler_id: str,
        pnr: str,
        master_secret: str,
    ) -> str:
        """
        Full pipeline: base64 decode → decrypt → plaintext.
        Reverse of encrypt_and_encode().

        Args:
            encoded: Base64-encoded encrypted string from LSB extraction
            traveler_id: Unique traveler ID
            pnr: Passenger Name Record
            master_secret: MASTER_STEG_SECRET from environment

        Returns:
            Decrypted plaintext string (the ICD-10 payload)
        """
        key = StegCrypto.derive_key(traveler_id, pnr, master_secret)
        ciphertext = StegCrypto.from_base64(encoded)
        plaintext = StegCrypto.decrypt(ciphertext, key)
        logger.debug(f"Decode+decrypt pipeline: {len(encoded)} chars → {len(plaintext)} chars")
        return plaintext
```

---

## SECTION 4 — INTEGRITY MODULE

### Step 4.1 — Create `app/steg/integrity.py`

```python
# app/steg/integrity.py
"""
Photo Integrity Verification Module.

When a steg photo is created, we compute its SHA-256 hash and store it in the database.
At every subsequent checkpoint, before extracting the hidden data, we re-compute the hash
and compare it to the stored value.

If the hash differs → the photo has been modified → reject it.

This catches:
- Any editing of the photo (cropping, filters, re-saving as JPEG, etc.)
- Deliberate tampering to hide health data
- Photo substitution attacks (traveler swaps their photo)
- File corruption

IMPORTANT: The steg photo MUST be saved as PNG.
JPEG compression is lossy and WILL destroy the LSB bits, making extraction impossible.
This module enforces PNG format and rejects any non-PNG input.
"""

import hashlib
import os
from pathlib import Path
from PIL import Image
from loguru import logger
from typing import Optional, Tuple


REQUIRED_FORMAT = "PNG"
PHOTO_STORAGE_DIR = "steg_photos"  # Relative to backend root. Use absolute path in production.


class PhotoIntegrity:
    """
    Handles SHA-256 hash computation and verification for steg photos.
    """

    @staticmethod
    def compute_hash(image_path: str) -> str:
        """
        Compute SHA-256 hash of a photo file.
        Reads raw file bytes — format-independent.

        Args:
            image_path: Path to the PNG photo file

        Returns:
            64-character lowercase hex SHA-256 hash string

        Raises:
            FileNotFoundError: If the file does not exist
            ValueError: If the file is not PNG format
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Photo not found: {image_path}")
        if not path.is_file():
            raise ValueError(f"Path is not a file: {image_path}")

        # Verify it's a PNG
        PhotoIntegrity._verify_png(image_path)

        # Compute hash in chunks to handle large files efficiently
        sha256 = hashlib.sha256()
        with open(image_path, "rb") as f:
            while chunk := f.read(65536):  # 64KB chunks
                sha256.update(chunk)

        file_hash = sha256.hexdigest()
        logger.debug(f"Hash computed: {path.name} → {file_hash[:16]}...")
        return file_hash

    @staticmethod
    def verify_hash(image_path: str, expected_hash: str) -> Tuple[bool, str]:
        """
        Verify a photo's SHA-256 hash against the stored expected value.

        Args:
            image_path: Path to the photo to verify
            expected_hash: The hash stored in the database when photo was created

        Returns:
            Tuple of (is_valid: bool, message: str)
            is_valid=True means photo has not been tampered with
        """
        try:
            actual_hash = PhotoIntegrity.compute_hash(image_path)

            if actual_hash == expected_hash:
                logger.debug(f"Hash verification PASSED: {Path(image_path).name}")
                return True, "Photo integrity verified. No tampering detected."
            else:
                logger.error(
                    f"Hash verification FAILED: {Path(image_path).name} | "
                    f"expected={expected_hash[:16]}... | actual={actual_hash[:16]}..."
                )
                return False, (
                    f"Photo hash mismatch. Expected: {expected_hash[:16]}... "
                    f"Got: {actual_hash[:16]}... Photo may have been tampered with."
                )

        except FileNotFoundError as e:
            return False, str(e)
        except Exception as e:
            logger.error(f"Hash verification error: {e}")
            return False, f"Hash verification failed with error: {e}"

    @staticmethod
    def ensure_png(image_path: str, output_path: Optional[str] = None) -> str:
        """
        Ensure a photo is saved as PNG format.
        If the input is JPEG or any other format, convert it to PNG.
        JPEG must be converted because JPEG compression destroys LSB data.

        Args:
            image_path: Path to input photo (any format)
            output_path: Optional output path. If None, replaces input with .png extension.

        Returns:
            Path to the PNG file (may be same as input if already PNG)
        """
        path = Path(image_path)

        # Check format
        with Image.open(image_path) as img:
            current_format = img.format

        if current_format == REQUIRED_FORMAT:
            logger.debug(f"Already PNG: {path.name}")
            return image_path

        # Convert to PNG
        if output_path is None:
            output_path = str(path.with_suffix(".png"))

        with Image.open(image_path) as img:
            # Convert to RGB if needed (removes alpha channel issues for JPEG input)
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGB")
            img.save(output_path, format="PNG", optimize=False)

        logger.info(f"Converted {current_format} → PNG: {path.name} → {Path(output_path).name}")
        return output_path

    @staticmethod
    def get_photo_metadata(image_path: str) -> dict:
        """
        Get metadata about a photo: dimensions, format, file size, capacity.

        The LSB capacity tells us how many bytes can be hidden in this photo.
        Capacity = (width × height × 3) ÷ 8 bytes
        (3 channels RGB, 1 bit per channel, 8 bits per byte)

        Returns dict with photo metadata including max steg payload capacity.
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Photo not found: {image_path}")

        with Image.open(image_path) as img:
            width, height = img.size
            format_ = img.format
            mode = img.mode

        file_size_bytes = path.stat().st_size
        # LSB capacity: 1 bit per channel, 3 channels (RGB), 8 bits per byte
        lsb_capacity_bytes = (width * height * 3) // 8

        return {
            "path": str(path),
            "filename": path.name,
            "format": format_,
            "mode": mode,
            "width": width,
            "height": height,
            "pixels": width * height,
            "file_size_bytes": file_size_bytes,
            "file_size_kb": round(file_size_bytes / 1024, 1),
            "lsb_capacity_bytes": lsb_capacity_bytes,
            "lsb_capacity_kb": round(lsb_capacity_bytes / 1024, 1),
            "is_png": format_ == REQUIRED_FORMAT,
        }

    @staticmethod
    def _verify_png(image_path: str) -> None:
        """Internal: raise ValueError if file is not PNG."""
        with Image.open(image_path) as img:
            if img.format != REQUIRED_FORMAT:
                raise ValueError(
                    f"Photo must be PNG format. Got: {img.format}. "
                    f"Call ensure_png() first to convert JPEG to PNG."
                )

    @staticmethod
    def get_photo_storage_path(traveler_id: str, checkpoint_number: int) -> str:
        """
        Build the standardized storage path for a traveler's steg photo.
        Format: steg_photos/{traveler_id}/cp{checkpoint_number}.png

        Args:
            traveler_id: Unique traveler system ID
            checkpoint_number: 1, 2, or 3

        Returns:
            Full path string for the steg photo
        """
        safe_id = traveler_id.replace("/", "_").replace("\\", "_")
        dir_path = Path(PHOTO_STORAGE_DIR) / safe_id
        dir_path.mkdir(parents=True, exist_ok=True)
        return str(dir_path / f"cp{checkpoint_number}.png")
```

---

## SECTION 5 — LSB ENGINE MODULE

### Step 5.1 — Create `app/steg/engine.py`

```python
# app/steg/engine.py
"""
LSB (Least Significant Bit) Steganography Engine.

THEORY:
Every pixel in a PNG image has 3 color channels: Red, Green, Blue.
Each channel is stored as an 8-bit integer (0-255).
The Least Significant Bit (LSB) of each channel contributes only 1/256 of the color value.

Changing the LSB:
  Red channel: 10110110 (182) → 10110111 (183)
  Color change: 182 → 183. Human eye cannot distinguish this difference.

We use 1 bit per channel × 3 channels per pixel = 3 bits per pixel.
A 3MP photo: 3,000,000 pixels × 3 bits = 9,000,000 bits = 1,125,000 bytes (~1.1 MB)
Our typical ICD-10 payload after encryption + base64: ~600-800 bytes
We use LESS THAN 0.1% of available capacity.

IMPLEMENTATION:
We use the `stegano` library which implements a clean, tested LSB algorithm.
The library handles the bit manipulation correctly.
We add a 4-byte little-endian length header before the payload so the extractor
knows exactly how many bits to read, and stops reading at the right point.

LENGTH HEADER FORMAT:
- 4 bytes, little-endian unsigned 32-bit integer
- Stores the number of characters in the payload string
- Embedded first, before the actual payload
- Total embedded data = 4 bytes (header) + N bytes (payload)

CAPACITY CHECK:
Before embedding, we verify the photo is large enough to hold the payload.
We raise an error if the photo is too small (shouldn't happen with any modern phone photo).
"""

import struct
from pathlib import Path
from PIL import Image
from stegano import lsb
from loguru import logger
from typing import Tuple, Optional


# Length header: 4 bytes, little-endian uint32
HEADER_FORMAT = "<I"       # < = little-endian, I = unsigned int (4 bytes)
HEADER_SIZE_BYTES = 4

# Minimum photo size to accept (very conservative — even 640x480 is fine)
MIN_PHOTO_WIDTH = 400
MIN_PHOTO_HEIGHT = 400


class LSBEngine:
    """
    Core LSB steganography engine.
    Wraps the stegano library with AeroHealth-specific conventions:
    - Length-prefixed payload
    - Capacity validation
    - PNG format enforcement
    - Comprehensive logging
    """

    @staticmethod
    def embed(
        image_path: str,
        payload: str,
        output_path: str,
    ) -> Tuple[str, int]:
        """
        Embed a text payload into a PNG image using LSB steganography.

        Process:
        1. Open and validate the image (must be PNG, must be large enough)
        2. Prepend 4-byte length header to payload
        3. Use stegano.lsb.hide() to embed into pixel LSBs
        4. Save result as PNG to output_path (lossless — preserves LSBs)
        5. Return output path and total bits written

        Args:
            image_path: Path to the input PNG photo (clean, no existing steg)
            payload: The Base64-encoded encrypted string to embed
            output_path: Path to save the steg output PNG

        Returns:
            Tuple of (output_path: str, bits_written: int)

        Raises:
            FileNotFoundError: Input image not found
            ValueError: Image not PNG, too small, or payload too large
            RuntimeError: stegano library error during embedding
        """
        # ── Validate input image ─────────────────────────────────────
        input_path = Path(image_path)
        if not input_path.exists():
            raise FileNotFoundError(f"Input image not found: {image_path}")

        with Image.open(image_path) as img:
            if img.format != "PNG":
                raise ValueError(
                    f"Input must be PNG format, got {img.format}. "
                    "Call PhotoIntegrity.ensure_png() before embedding."
                )
            width, height = img.size
            if width < MIN_PHOTO_WIDTH or height < MIN_PHOTO_HEIGHT:
                raise ValueError(
                    f"Photo too small: {width}x{height}. "
                    f"Minimum: {MIN_PHOTO_WIDTH}x{MIN_PHOTO_HEIGHT}"
                )

        # ── Check capacity ───────────────────────────────────────────
        lsb_capacity_bytes = (width * height * 3) // 8
        header_bytes = HEADER_SIZE_BYTES
        payload_bytes = len(payload.encode("utf-8"))
        total_bytes_needed = header_bytes + payload_bytes

        if total_bytes_needed > lsb_capacity_bytes:
            raise ValueError(
                f"Payload too large for this image. "
                f"Need {total_bytes_needed} bytes, "
                f"image capacity is {lsb_capacity_bytes} bytes. "
                f"Use a larger photo."
            )

        logger.debug(
            f"Capacity check: image={lsb_capacity_bytes} bytes | "
            f"payload={total_bytes_needed} bytes | "
            f"usage={100*total_bytes_needed/lsb_capacity_bytes:.2f}%"
        )

        # ── Build length-prefixed payload ────────────────────────────
        # Pack the payload length as 4-byte little-endian uint32
        # Convert to character representation for stegano (works with text)
        length_header = struct.pack(HEADER_FORMAT, payload_bytes)

        # Stegano's lsb.hide() expects a string message
        # We encode the binary header as Latin-1 (preserves all byte values 0-255)
        header_str = length_header.decode("latin-1")
        full_message = header_str + payload

        # ── Embed using stegano ──────────────────────────────────────
        try:
            secret_image = lsb.hide(image_path, full_message)
            secret_image.save(output_path, format="PNG")
        except Exception as e:
            raise RuntimeError(f"LSB embedding failed: {e}")

        bits_written = total_bytes_needed * 8
        logger.info(
            f"Embedded: {payload_bytes} bytes payload | "
            f"{bits_written} bits written | "
            f"output={Path(output_path).name}"
        )
        return output_path, bits_written

    @staticmethod
    def extract(image_path: str) -> str:
        """
        Extract a length-prefixed payload from a steg PNG image.

        Process:
        1. Open and validate the image (must be PNG)
        2. Use stegano.lsb.reveal() to read ALL embedded bits
        3. Read the first 4 bytes as the length header
        4. Read exactly that many bytes as the payload
        5. Return the payload string (Base64-encoded encrypted data)

        Args:
            image_path: Path to the steg PNG photo

        Returns:
            The embedded payload string (Base64-encoded encrypted data)

        Raises:
            FileNotFoundError: Image not found
            ValueError: Image not PNG, no steg data found, or extraction failed
            RuntimeError: stegano library error during extraction
        """
        # ── Validate input ───────────────────────────────────────────
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Steg image not found: {image_path}")

        with Image.open(image_path) as img:
            if img.format != "PNG":
                raise ValueError(
                    f"Can only extract from PNG images. Got {img.format}. "
                    "JPEG compression destroys LSB data."
                )

        # ── Extract full message using stegano ───────────────────────
        try:
            full_message = lsb.reveal(image_path)
        except Exception as e:
            raise RuntimeError(f"LSB extraction failed: {e}")

        if not full_message:
            raise ValueError(
                "No steganography data found in this image. "
                "Either the image has no embedded data, or it was saved in a lossy format."
            )

        # ── Parse length header ──────────────────────────────────────
        if len(full_message) < HEADER_SIZE_BYTES:
            raise ValueError(
                f"Extracted data too short to contain length header. "
                f"Got {len(full_message)} chars, need at least {HEADER_SIZE_BYTES}."
            )

        # Decode header bytes back to binary
        try:
            header_bytes = full_message[:HEADER_SIZE_BYTES].encode("latin-1")
            payload_length = struct.unpack(HEADER_FORMAT, header_bytes)[0]
        except Exception as e:
            raise ValueError(f"Failed to parse length header: {e}")

        if payload_length <= 0:
            raise ValueError(f"Invalid payload length in header: {payload_length}")

        # ── Extract exactly payload_length characters ─────────────────
        payload_start = HEADER_SIZE_BYTES
        payload_end = payload_start + payload_length

        if len(full_message) < payload_end:
            raise ValueError(
                f"Extracted data incomplete. "
                f"Header says {payload_length} bytes, but only "
                f"{len(full_message) - HEADER_SIZE_BYTES} bytes available."
            )

        payload = full_message[payload_start:payload_end]

        logger.info(
            f"Extracted: {payload_length} bytes from {path.name} | "
            f"payload_preview={payload[:20]}..."
        )
        return payload

    @staticmethod
    def capacity_check(image_path: str, payload: str) -> dict:
        """
        Check if a photo has enough LSB capacity for a payload.
        Does NOT modify the image. Use for pre-flight checks.

        Returns dict with capacity stats.
        """
        with Image.open(image_path) as img:
            width, height = img.size

        lsb_capacity = (width * height * 3) // 8
        payload_bytes = len(payload.encode("utf-8")) + HEADER_SIZE_BYTES
        fits = payload_bytes <= lsb_capacity

        return {
            "image_path": image_path,
            "image_dimensions": f"{width}x{height}",
            "lsb_capacity_bytes": lsb_capacity,
            "payload_bytes_needed": payload_bytes,
            "payload_fits": fits,
            "usage_percent": round(100 * payload_bytes / lsb_capacity, 2) if lsb_capacity > 0 else 0,
            "bytes_remaining": lsb_capacity - payload_bytes if fits else 0,
        }
```

---

## SECTION 6 — ORCHESTRATION SERVICE

### Step 6.1 — Create `app/steg/steg_service.py`

```python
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
from app.config import settings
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
            master_secret=settings.master_steg_secret,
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
            master_secret=settings.master_steg_secret,
        )

        # ── Step 4: Parse and verify payload signature ─────────────────
        steg_payload = PayloadBuilder.parse(
            payload_str=decrypted_payload_str,
            master_secret=settings.master_steg_secret,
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
```

---

## SECTION 7 — INTERNAL-ONLY FASTAPI ROUTER

### Step 7.1 — Create `app/steg/steg_router.py`

```python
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

from fastapi import APIRouter, Depends, Request, UploadFile, File, Form
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.dependencies import require_internal_token
from app.steg.steg_service import StegService
from pydantic import BaseModel
from typing import Optional, List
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
```

---

## SECTION 8 — MODULE INIT AND REGISTRATION

### Step 8.1 — Create `app/steg/__init__.py`

```python
# app/steg/__init__.py
"""
AeroHealth Sentinel — Steganography Module
COMPANY CONFIDENTIAL — DO NOT SHARE

Public interface:
    StegService  — main orchestration service
    StegPayload  — payload dataclass
    router       — FastAPI router (internal endpoints only)
"""

from app.steg.steg_service import StegService
from app.steg.payload import StegPayload, PayloadBuilder
from app.steg.steg_router import router

__all__ = ["StegService", "StegPayload", "PayloadBuilder", "router"]
```

### Step 8.2 — Register Router in `app/main.py`

Open `app/main.py` and add the steg router import and registration.
Find the routers section and add:

```python
# In app/main.py — ADD these lines in the routers section

from app.steg.steg_router import router as steg_router

# Register AFTER all public routers — always last
app.include_router(steg_router, prefix="/api/v1/internal")
# This makes all steg endpoints at: /api/v1/internal/steg/embed etc.
# In production nginx config: deny all /api/v1/internal/* from public IP ranges
```

### Step 8.3 — Update `app/steg/steg_stub.py` to Use Real Service

Now that the real module exists, update the stub to delegate to the real service.
Replace the entire content of `app/steg/steg_stub.py`:

```python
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
```

---

## SECTION 9 — TEST SUITE

### Step 9.1 — Create `app/steg/tests/__init__.py`

Empty file.

### Step 9.2 — Create `app/steg/tests/test_crypto.py`

```python
# app/steg/tests/test_crypto.py
import pytest
from app.steg.crypto import StegCrypto


MASTER_SECRET = "test-master-secret-never-use-in-production"
TRAVELER_ID = "TRV-8821"
PNR = "AI302"
ALT_PNR = "AI999"


class TestKeyDerivation:

    def test_derive_key_returns_32_bytes(self):
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        assert len(key) == 32, f"Expected 32 bytes, got {len(key)}"

    def test_derive_key_is_deterministic(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        assert key1 == key2, "Same inputs must always produce same key"

    def test_different_pnr_produces_different_key(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key(TRAVELER_ID, ALT_PNR, MASTER_SECRET)
        assert key1 != key2, "Different PNR must produce different key"

    def test_different_traveler_produces_different_key(self):
        key1 = StegCrypto.derive_key("TRV-001", PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key("TRV-002", PNR, MASTER_SECRET)
        assert key1 != key2, "Different traveler IDs must produce different keys"

    def test_different_master_secret_produces_different_key(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, "secret-A")
        key2 = StegCrypto.derive_key(TRAVELER_ID, PNR, "secret-B")
        assert key1 != key2, "Different master secrets must produce different keys"

    def test_empty_traveler_id_raises(self):
        with pytest.raises(ValueError):
            StegCrypto.derive_key("", PNR, MASTER_SECRET)

    def test_empty_pnr_raises(self):
        with pytest.raises(ValueError):
            StegCrypto.derive_key(TRAVELER_ID, "", MASTER_SECRET)


class TestEncryptDecrypt:

    def test_encrypt_produces_bytes(self):
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ct = StegCrypto.encrypt("hello world", key)
        assert isinstance(ct, bytes)
        assert len(ct) > 12, "Ciphertext must be longer than IV (12 bytes)"

    def test_encrypt_decrypt_roundtrip(self):
        plaintext = "VERSION:1|PNR:AI302|UID:TRV-8821|VITALS:T:38.7,HR:102"
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ciphertext = StegCrypto.encrypt(plaintext, key)
        recovered = StegCrypto.decrypt(ciphertext, key)
        assert recovered == plaintext

    def test_encrypt_is_non_deterministic(self):
        """Each encryption produces different ciphertext (random IV)."""
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ct1 = StegCrypto.encrypt("same message", key)
        ct2 = StegCrypto.encrypt("same message", key)
        assert ct1 != ct2, "Encryption must be non-deterministic (random IV)"

    def test_wrong_key_fails_decryption(self):
        key1 = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        key2 = StegCrypto.derive_key(TRAVELER_ID, ALT_PNR, MASTER_SECRET)
        ciphertext = StegCrypto.encrypt("secret data", key1)
        with pytest.raises(Exception):  # InvalidTag or similar
            StegCrypto.decrypt(ciphertext, key2)

    def test_tampered_ciphertext_fails(self):
        key = StegCrypto.derive_key(TRAVELER_ID, PNR, MASTER_SECRET)
        ciphertext = bytearray(StegCrypto.encrypt("original data", key))
        # Flip a bit in the ciphertext (after the IV)
        ciphertext[15] ^= 0xFF
        with pytest.raises(Exception):
            StegCrypto.decrypt(bytes(ciphertext), key)


class TestFullPipeline:

    def test_encrypt_encode_decode_decrypt_roundtrip(self):
        plaintext = "VERSION:1|PNR:AI302|UID:TRV-8821|CP:1|AIRPORT:NBO|SIG:abcdef1234567890"
        encoded = StegCrypto.encrypt_and_encode(plaintext, TRAVELER_ID, PNR, MASTER_SECRET)
        assert isinstance(encoded, str)
        recovered = StegCrypto.decode_and_decrypt(encoded, TRAVELER_ID, PNR, MASTER_SECRET)
        assert recovered == plaintext

    def test_wrong_pnr_in_decode_fails(self):
        plaintext = "test payload"
        encoded = StegCrypto.encrypt_and_encode(plaintext, TRAVELER_ID, PNR, MASTER_SECRET)
        with pytest.raises(Exception):
            StegCrypto.decode_and_decrypt(encoded, TRAVELER_ID, ALT_PNR, MASTER_SECRET)
```

### Step 9.3 — Create `app/steg/tests/test_payload.py`

```python
# app/steg/tests/test_payload.py
import pytest
from app.steg.payload import PayloadBuilder, StegPayload


MASTER_SECRET = "test-master-secret-payload"


class TestPayloadBuild:

    def _sample_payload(self):
        return StegPayload(
            checkpoint_number=1,
            pnr="AI302",
            traveler_uid="TRV-8821",
            geo_latitude=1.2860,
            geo_longitude=36.8170,
            airport_code="NBO",
            timestamp=1718000000,
            icd10_codes=["A98.4", "R50.9", "R53.83"],
            temperature=38.7,
            heart_rate=102,
            respiration_rate=18,
            weight=68.0,
            swab_result="NEG",
            status="WATCH",
            agent_id="AGT-042",
        )

    def test_build_returns_string(self):
        p = self._sample_payload()
        result = PayloadBuilder.build(p, MASTER_SECRET)
        assert isinstance(result, str)

    def test_build_contains_required_fields(self):
        p = self._sample_payload()
        result = PayloadBuilder.build(p, MASTER_SECRET)
        assert "VERSION:1" in result
        assert "PNR:AI302" in result
        assert "UID:TRV-8821" in result
        assert "AIRPORT:NBO" in result
        assert "A98.4" in result
        assert "SIG:" in result

    def test_build_parse_roundtrip(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        recovered = PayloadBuilder.parse(payload_str, MASTER_SECRET)

        assert recovered.pnr == p.pnr
        assert recovered.airport_code == p.airport_code
        assert recovered.temperature == p.temperature
        assert recovered.heart_rate == p.heart_rate
        assert recovered.swab_result == p.swab_result
        assert "A98.4" in recovered.icd10_codes

    def test_tampered_payload_rejected(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        tampered = payload_str.replace("T:38.7", "T:36.0")
        with pytest.raises(ValueError, match="signature"):
            PayloadBuilder.parse(tampered, MASTER_SECRET)

    def test_wrong_secret_rejected(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        with pytest.raises(ValueError):
            PayloadBuilder.parse(payload_str, "wrong-secret")

    def test_missing_pnr_raises(self):
        p = self._sample_payload()
        p.pnr = ""
        with pytest.raises(ValueError, match="PNR"):
            PayloadBuilder.build(p, MASTER_SECRET)

    def test_payload_size_is_small(self):
        p = self._sample_payload()
        payload_str = PayloadBuilder.build(p, MASTER_SECRET)
        size = len(payload_str.encode("utf-8"))
        assert size < 1024, f"Payload should be under 1KB, got {size} bytes"


class TestPayloadParsing:

    def test_empty_payload_raises(self):
        with pytest.raises(ValueError):
            PayloadBuilder.parse("", MASTER_SECRET)

    def test_malformed_payload_raises(self):
        with pytest.raises(ValueError):
            PayloadBuilder.parse("NOT|A|VALID|PAYLOAD", MASTER_SECRET)
```

### Step 9.4 — Create `app/steg/tests/test_engine.py`

```python
# app/steg/tests/test_engine.py
import pytest
import os
import tempfile
from PIL import Image
from app.steg.engine import LSBEngine


def make_test_png(width=800, height=600) -> str:
    """Create a temporary PNG file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        img = Image.new("RGB", (width, height), color=(128, 64, 200))
        img.save(f.name, format="PNG")
        return f.name


def make_test_jpeg() -> str:
    """Create a temporary JPEG file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        img = Image.new("RGB", (400, 300), color=(100, 150, 200))
        img.save(f.name, format="JPEG")
        return f.name


class TestLSBEngine:

    def test_embed_and_extract_roundtrip(self):
        input_path = make_test_png(800, 600)
        output_path = input_path.replace(".png", "_steg.png")
        payload = "Hello AeroHealth Sentinel — Test Payload 12345"

        try:
            result_path, bits = LSBEngine.embed(input_path, payload, output_path)
            assert os.path.exists(result_path)
            assert bits > 0

            extracted = LSBEngine.extract(result_path)
            assert extracted == payload
        finally:
            for p in [input_path, output_path]:
                if os.path.exists(p):
                    os.unlink(p)

    def test_embed_large_payload(self):
        """Embed a realistic ICD-10 payload (600 chars)."""
        input_path = make_test_png(1920, 1080)
        output_path = input_path.replace(".png", "_steg.png")
        payload = "VERSION:1|CP:2|PNR:AI302|UID:TRV-8821|GEO:1.2860,36.8170|AIRPORT:DXB|TS:1718000000|ICD:A98.4,R50.9,R53.83,M79.3|VITALS:T:38.7,HR:102,RR:18,W:68.0|SWAB:NEG|STATUS:WATCH|AGENT:AGT-042|SIG:a3f8d9e1b2c4f5a6" * 2

        try:
            result_path, bits = LSBEngine.embed(input_path, payload, output_path)
            extracted = LSBEngine.extract(result_path)
            assert extracted == payload
        finally:
            for p in [input_path, output_path]:
                if os.path.exists(p):
                    os.unlink(p)

    def test_jpeg_input_rejected(self):
        jpeg_path = make_test_jpeg()
        output_path = jpeg_path.replace(".jpg", "_steg.png")
        try:
            with pytest.raises(ValueError, match="PNG"):
                LSBEngine.embed(jpeg_path, "test payload", output_path)
        finally:
            if os.path.exists(jpeg_path):
                os.unlink(jpeg_path)

    def test_photo_too_small_raises(self):
        tiny_png = make_test_png(10, 10)
        output_path = tiny_png.replace(".png", "_steg.png")
        try:
            with pytest.raises(ValueError):
                LSBEngine.embed(tiny_png, "even small payload", output_path)
        finally:
            if os.path.exists(tiny_png):
                os.unlink(tiny_png)

    def test_payload_too_large_raises(self):
        small_png = make_test_png(500, 500)
        output_path = small_png.replace(".png", "_steg.png")
        huge_payload = "X" * 200_000  # 200KB payload won't fit in 500x500
        try:
            with pytest.raises(ValueError, match="too large"):
                LSBEngine.embed(small_png, huge_payload, output_path)
        finally:
            if os.path.exists(small_png):
                os.unlink(small_png)

    def test_extract_from_clean_image_raises(self):
        clean_png = make_test_png(800, 600)
        try:
            with pytest.raises((ValueError, RuntimeError)):
                LSBEngine.extract(clean_png)
        finally:
            if os.path.exists(clean_png):
                os.unlink(clean_png)

    def test_capacity_check_accurate(self):
        png_path = make_test_png(1000, 1000)
        try:
            cap = LSBEngine.capacity_check(png_path, "test")
            expected = (1000 * 1000 * 3) // 8
            assert cap["lsb_capacity_bytes"] == expected
            assert cap["payload_fits"] is True
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)


class TestIntegrityModule:

    def test_hash_consistent(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            h1 = PhotoIntegrity.compute_hash(png_path)
            h2 = PhotoIntegrity.compute_hash(png_path)
            assert h1 == h2
            assert len(h1) == 64  # SHA-256 hex = 64 chars
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_modified_file_different_hash(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            original_hash = PhotoIntegrity.compute_hash(png_path)
            # Modify the file
            with open(png_path, "ab") as f:
                f.write(b"\x00\x01\x02")
            new_hash = PhotoIntegrity.compute_hash(png_path)
            assert original_hash != new_hash
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_hash_verification_passes(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            stored_hash = PhotoIntegrity.compute_hash(png_path)
            is_valid, msg = PhotoIntegrity.verify_hash(png_path, stored_hash)
            assert is_valid is True
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_hash_verification_fails_on_tamper(self):
        from app.steg.integrity import PhotoIntegrity
        png_path = make_test_png(800, 600)
        try:
            stored_hash = PhotoIntegrity.compute_hash(png_path)
            # Tamper with stored hash
            bad_hash = "a" * 64
            is_valid, msg = PhotoIntegrity.verify_hash(png_path, bad_hash)
            assert is_valid is False
            assert "tampered" in msg.lower() or "mismatch" in msg.lower()
        finally:
            if os.path.exists(png_path):
                os.unlink(png_path)

    def test_jpeg_conversion_to_png(self):
        from app.steg.integrity import PhotoIntegrity
        jpeg_path = make_test_jpeg()
        try:
            png_path = PhotoIntegrity.ensure_png(jpeg_path)
            assert png_path.endswith(".png")
            with Image.open(png_path) as img:
                assert img.format == "PNG"
        finally:
            for p in [jpeg_path]:
                if os.path.exists(p):
                    os.unlink(p)
```

---

## SECTION 10 — RUN AND VERIFY

### Step 10.1 — Create steg_photos directory

```bash
cd backend
mkdir -p steg_photos
echo "steg_photos/" >> .gitignore
```

### Step 10.2 — Run the Test Suite

```bash
cd backend
source venv/bin/activate

# Install aiosqlite for async testing
pip install aiosqlite

# Run steg tests only
pytest app/steg/tests/ -v --tb=short

# Expected output:
# test_crypto.py::TestKeyDerivation::test_derive_key_returns_32_bytes PASSED
# test_crypto.py::TestKeyDerivation::test_derive_key_is_deterministic PASSED
# test_crypto.py::TestKeyDerivation::test_different_pnr_produces_different_key PASSED
# test_crypto.py::TestKeyDerivation::test_different_traveler_produces_different_key PASSED
# test_crypto.py::TestKeyDerivation::test_different_master_secret_produces_different_key PASSED
# test_crypto.py::TestKeyDerivation::test_empty_traveler_id_raises PASSED
# test_crypto.py::TestKeyDerivation::test_empty_pnr_raises PASSED
# test_crypto.py::TestEncryptDecrypt::test_encrypt_produces_bytes PASSED
# test_crypto.py::TestEncryptDecrypt::test_encrypt_decrypt_roundtrip PASSED
# test_crypto.py::TestEncryptDecrypt::test_encrypt_is_non_deterministic PASSED
# test_crypto.py::TestEncryptDecrypt::test_wrong_key_fails_decryption PASSED
# test_crypto.py::TestEncryptDecrypt::test_tampered_ciphertext_fails PASSED
# test_crypto.py::TestFullPipeline::test_encrypt_encode_decode_decrypt_roundtrip PASSED
# test_crypto.py::TestFullPipeline::test_wrong_pnr_in_decode_fails PASSED
# test_payload.py::TestPayloadBuild::test_build_returns_string PASSED
# test_payload.py::TestPayloadBuild::test_build_contains_required_fields PASSED
# test_payload.py::TestPayloadBuild::test_build_parse_roundtrip PASSED
# test_payload.py::TestPayloadBuild::test_tampered_payload_rejected PASSED
# test_payload.py::TestPayloadBuild::test_wrong_secret_rejected PASSED
# test_payload.py::TestPayloadBuild::test_missing_pnr_raises PASSED
# test_payload.py::TestPayloadBuild::test_payload_size_is_small PASSED
# test_payload.py::TestPayloadParsing::test_empty_payload_raises PASSED
# test_payload.py::TestPayloadParsing::test_malformed_payload_raises PASSED
# test_engine.py::TestLSBEngine::test_embed_and_extract_roundtrip PASSED
# test_engine.py::TestLSBEngine::test_embed_large_payload PASSED
# test_engine.py::TestLSBEngine::test_jpeg_input_rejected PASSED
# test_engine.py::TestLSBEngine::test_photo_too_small_raises PASSED
# test_engine.py::TestLSBEngine::test_payload_too_large_raises PASSED
# test_engine.py::TestLSBEngine::test_extract_from_clean_image_raises PASSED
# test_engine.py::TestLSBEngine::test_capacity_check_accurate PASSED
# test_engine.py::TestIntegrityModule::test_hash_consistent PASSED
# test_engine.py::TestIntegrityModule::test_modified_file_different_hash PASSED
# test_engine.py::TestIntegrityModule::test_hash_verification_passes PASSED
# test_engine.py::TestIntegrityModule::test_hash_verification_fails_on_tamper PASSED
# test_engine.py::TestIntegrityModule::test_jpeg_conversion_to_png PASSED
# ============ 34 passed ============
```

### Step 10.3 — Manual Integration Smoke Test

Run this script manually after the server is running to verify the full steg pipeline end-to-end:

```python
# smoke_test_steg.py — run with: python smoke_test_steg.py
"""
Smoke test: runs the full steg pipeline without the database.
Creates a test PNG, embeds a payload, extracts it, and verifies correctness.
"""
import os
import tempfile
from PIL import Image
from app.steg.payload import PayloadBuilder, StegPayload
from app.steg.crypto import StegCrypto
from app.steg.engine import LSBEngine
from app.steg.integrity import PhotoIntegrity

MASTER_SECRET = "smoke-test-secret-not-for-production"
TRAVELER_ID = "TRV-SMOKE-001"
PNR = "AI302"

print("=" * 60)
print("AeroHealth Sentinel — Steganography Smoke Test")
print("=" * 60)

# Step 1: Create a test photo
print("\n[1] Creating test PNG photo (1920x1080)...")
with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
    img = Image.new("RGB", (1920, 1080), color=(73, 109, 137))
    img.save(f.name, format="PNG")
    photo_path = f.name
print(f"    Photo created: {photo_path}")

# Step 2: Build payload
print("\n[2] Building ICD-10 payload...")
p = StegPayload(
    checkpoint_number=1,
    pnr=PNR,
    traveler_uid=TRAVELER_ID,
    geo_latitude=1.2860,
    geo_longitude=36.8170,
    airport_code="NBO",
    icd10_codes=["A98.4", "R50.9", "R53.83"],
    temperature=38.7,
    heart_rate=102,
    respiration_rate=18,
    weight=68.0,
    swab_result="NEG",
    status="WATCH",
    agent_id="AGT-042",
)
payload_str = PayloadBuilder.build(p, MASTER_SECRET)
print(f"    Payload: {len(payload_str)} bytes")
print(f"    Preview: {payload_str[:80]}...")

# Step 3: Encrypt
print("\n[3] Encrypting payload (AES-256-GCM)...")
encrypted = StegCrypto.encrypt_and_encode(payload_str, TRAVELER_ID, PNR, MASTER_SECRET)
print(f"    Encrypted: {len(encrypted)} chars (Base64)")

# Step 4: Capacity check
print("\n[4] Checking photo capacity...")
cap = LSBEngine.capacity_check(photo_path, encrypted)
print(f"    Photo capacity: {cap['lsb_capacity_bytes']:,} bytes")
print(f"    Payload needs:  {cap['payload_bytes_needed']:,} bytes")
print(f"    Usage:          {cap['usage_percent']}%")
assert cap["payload_fits"], "Payload does not fit!"
print("    ✅ Payload fits")

# Step 5: Embed
print("\n[5] Embedding into photo (LSB steganography)...")
output_path = photo_path.replace(".png", "_steg.png")
result_path, bits = LSBEngine.embed(photo_path, encrypted, output_path)
print(f"    Output: {result_path}")
print(f"    Bits written: {bits:,}")

# Step 6: Compute integrity hash
print("\n[6] Computing integrity hash...")
hash_val = PhotoIntegrity.compute_hash(result_path)
print(f"    SHA-256: {hash_val}")

# Step 7: Verify integrity
print("\n[7] Verifying integrity...")
is_valid, msg = PhotoIntegrity.verify_hash(result_path, hash_val)
print(f"    Valid: {is_valid} | {msg}")
assert is_valid

# Step 8: Extract
print("\n[8] Extracting from steg photo...")
extracted_encoded = LSBEngine.extract(result_path)
print(f"    Extracted: {len(extracted_encoded)} chars")
assert extracted_encoded == encrypted, "Extracted data does not match embedded data!"
print("    ✅ Extraction matches embedding")

# Step 9: Decrypt
print("\n[9] Decrypting extracted payload...")
decrypted = StegCrypto.decode_and_decrypt(extracted_encoded, TRAVELER_ID, PNR, MASTER_SECRET)
print(f"    Decrypted: {len(decrypted)} chars")
assert decrypted == payload_str, "Decrypted data does not match original!"
print("    ✅ Decryption matches original payload")

# Step 10: Parse and verify
print("\n[10] Parsing and verifying payload signature...")
recovered = PayloadBuilder.parse(decrypted, MASTER_SECRET)
assert recovered.pnr == PNR
assert recovered.airport_code == "NBO"
assert recovered.temperature == 38.7
assert recovered.heart_rate == 102
assert "A98.4" in recovered.icd10_codes
print(f"    ✅ PNR: {recovered.pnr}")
print(f"    ✅ Airport: {recovered.airport_code}")
print(f"    ✅ Temperature: {recovered.temperature}°C")
print(f"    ✅ Heart rate: {recovered.heart_rate} bpm")
print(f"    ✅ ICD-10 codes: {recovered.icd10_codes}")
print(f"    ✅ Swab: {recovered.swab_result}")
print(f"    ✅ Signature: VALID")

# Cleanup
os.unlink(photo_path)
os.unlink(result_path)

print("\n" + "=" * 60)
print("✅ ALL 10 SMOKE TEST STEPS PASSED")
print("Steganography module is working correctly.")
print("=" * 60)
```

Run it:
```bash
cd backend
source venv/bin/activate
python smoke_test_steg.py
```

---

## CHECKLIST — AGENT COMPLETION VERIFICATION

Verify every item before marking Task 2 complete:

- [ ] `pip install stegano Pillow cryptography` completed inside venv
- [ ] `python -c "from stegano import lsb; from cryptography.hazmat.primitives.ciphers.aead import AESGCM; print('OK')"` passes
- [ ] `app/steg/payload.py` — StegPayload dataclass + PayloadBuilder with build/parse/sign
- [ ] `app/steg/crypto.py` — StegCrypto with derive_key/encrypt/decrypt/encode/decode
- [ ] `app/steg/integrity.py` — PhotoIntegrity with compute_hash/verify_hash/ensure_png
- [ ] `app/steg/engine.py` — LSBEngine with embed/extract/capacity_check
- [ ] `app/steg/steg_service.py` — StegService with embed_health_data/extract_health_data
- [ ] `app/steg/steg_router.py` — Router with /embed, /extract, /integrity endpoints
- [ ] All endpoints require `X-Internal-Token` header — verified in code
- [ ] `app/steg/__init__.py` — exports StegService, StegPayload, PayloadBuilder, router
- [ ] `app/steg/steg_stub.py` — updated to delegate to real StegService
- [ ] Steg router registered in `app/main.py` under `/api/v1/internal`
- [ ] `steg_photos/` directory created and added to `.gitignore`
- [ ] `app/steg/tests/` folder with all 4 test files created
- [ ] `pytest app/steg/tests/ -v` — all 34 tests pass
- [ ] `python smoke_test_steg.py` — all 10 steps pass
- [ ] No AES key is stored anywhere in the codebase — confirmed by grep
- [ ] MASTER_STEG_SECRET only comes from environment variables — never hardcoded

---

> **SECURITY REMINDER:** Run this grep to confirm no secrets are hardcoded:
> ```bash
> grep -r "master_steg_secret\|MASTER_STEG\|aes_key\|derive_key" app/steg/ --include="*.py" | grep -v "settings\." | grep -v "def \|Args:\|Returns:\|#"
> ```
> This should return zero results that contain actual secret values.
> All key references should point to `settings.master_steg_secret` only.

> **STEG PHOTOS REMINDER:** The `steg_photos/` directory contains sensitive
> files that carry encrypted patient health data. In production:
> - Store on encrypted disk volume
> - Set strict file permissions (chmod 600)
> - Back up with encryption
> - Never expose via HTTP file serving
