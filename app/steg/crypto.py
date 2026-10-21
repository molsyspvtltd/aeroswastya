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
