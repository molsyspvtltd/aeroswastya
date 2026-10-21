"""
Security utilities for authentication and encryption
Handles JWT, OTP, HMAC, and audit hashing
"""
import secrets
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from app.core.config import settings


# ============== OTP GENERATION ==============

def generate_otp(length: int = 6) -> str:
    """Generate a random numeric OTP"""
    return "".join([str(secrets.randbelow(10)) for _ in range(length)])


# ============== JWT TOKENS ==============

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token

    Args:
        data: Payload dict (must include 'sub' for user_id)
        expires_delta: Optional expiration time override

    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create JWT refresh token (longer expiration)

    Args:
        data: Payload dict (must include 'sub' for user_id)

    Returns:
        Encoded JWT refresh token string
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh",
        "jti": secrets.token_urlsafe(32)  # Unique token ID for revocation
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """
    Decode and verify JWT token

    Args:
        token: Encoded JWT string

    Returns:
        Decoded payload dict

    Raises:
        JWTError: If token is invalid, expired, or tampered
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        raise JWTError(f"Token validation failed: {str(e)}")


# ============== HMAC KEY DERIVATION ==============

def derive_steg_key(traveler_id: int, pnr: str) -> bytes:
    """
    Derive AES encryption key for steganography using HMAC-SHA256

    Args:
        traveler_id: Unique traveler identifier
        pnr: Passenger Name Record

    Returns:
        32-byte AES-256 key

    Security:
        - Uses HMAC-SHA256 with master secret
        - Deterministic: same (traveler_id, pnr) = same key
        - Key never stored in database
    """
    message = f"{traveler_id}:{pnr}".encode("utf-8")
    master_secret = settings.STEG_MASTER_SECRET.encode("utf-8")

    key = hmac.new(master_secret, message, hashlib.sha256).digest()
    return key  # 32 bytes for AES-256


# ============== PHOTO INTEGRITY ==============

def compute_photo_hash(photo_bytes: bytes) -> str:
    """
    Compute SHA-256 hash of photo for integrity verification

    Args:
        photo_bytes: Raw photo binary data

    Returns:
        Hexadecimal SHA-256 hash string (64 chars)
    """
    return hashlib.sha256(photo_bytes).hexdigest()


# ============== AUDIT HASH CHAIN ==============

def compute_audit_hash(
    action: str,
    actor_id: Optional[int],
    target_entity: Optional[str],
    target_id: Optional[int],
    details: Optional[Dict],
    previous_hash: Optional[str],
    timestamp: datetime
) -> str:
    """
    Compute SHA-256 hash for audit log entry (blockchain-inspired)

    Args:
        action: Action name (e.g., "USER_REGISTERED")
        actor_id: User who performed action
        target_entity: Entity affected (e.g., "User")
        target_id: ID of affected entity
        details: Additional event context
        previous_hash: Hash of previous audit log entry
        timestamp: Event timestamp

    Returns:
        Hexadecimal SHA-256 hash string

    Security:
        - Creates tamper-evident chain
        - Changing any historical entry breaks all subsequent hashes
    """
    import json

    # Build canonical string representation
    hash_input = "|".join([
        action,
        str(actor_id) if actor_id else "SYSTEM",
        target_entity or "",
        str(target_id) if target_id else "",
        json.dumps(details, sort_keys=True) if details else "{}",
        previous_hash or "GENESIS",
        timestamp.isoformat()
    ])

    return hashlib.sha256(hash_input.encode("utf-8")).hexdigest()


# ============== PAYLOAD SIGNATURE ==============

def sign_payload(payload: str) -> str:
    """
    Sign ICD-10 compressed payload with HMAC-SHA256

    Args:
        payload: Pipe-delimited payload string

    Returns:
        Hexadecimal HMAC signature (64 chars)
    """
    master_secret = settings.STEG_MASTER_SECRET.encode("utf-8")
    signature = hmac.new(master_secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return signature


def verify_payload_signature(payload: str, signature: str) -> bool:
    """
    Verify HMAC signature of payload

    Args:
        payload: Pipe-delimited payload string
        signature: Expected HMAC signature

    Returns:
        True if signature is valid, False otherwise
    """
    expected_signature = sign_payload(payload)
    return hmac.compare_digest(expected_signature, signature)


# ============== DATABASE ROW INTEGRITY ==============

def compute_row_hash(row_data: Dict[str, Any]) -> str:
    """
    Compute SHA-256 hash of database row for integrity verification

    Args:
        row_data: Dictionary of row fields to hash

    Returns:
        Hexadecimal SHA-256 hash string (64 chars)

    Security:
        - Creates tamper-evident hash of sensitive data
        - Useful for verifying data hasn't been modified
    """
    import json

    # Create canonical string representation (sorted keys for determinism)
    canonical = json.dumps(row_data, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
