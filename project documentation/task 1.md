
# AeroHealth Sentinel — Backend Build Instructions
## For AI Coding Agent (Claude Sonnet via AWS Bedrock)

---

> **READ THIS FIRST — AGENT INSTRUCTIONS**
>
> You are building the complete Python FastAPI backend for AeroHealth Sentinel — a cross-border traveler health monitoring platform that detects Ebola and other hemorrhagic fever risks across 3 international airport checkpoints.
>
> - Execute every step in the exact order listed. Do not skip steps.
> - Every package must be installed inside a Python virtual environment named `venv`.
> - All code must be production-grade: async, typed, documented, and tested.
> - Do not hallucinate libraries. Use only the packages listed in each step.
> - When a file path is specified, create the file at exactly that path.
> - When a function signature is specified, implement it exactly as shown.
> - At the end of every major step, run the verification command listed and confirm it passes before moving to the next step.

---

## PROJECT OVERVIEW

**System:** AeroHealth Sentinel
**Purpose:** Monitor international travelers' health across 3 airport checkpoints (Origin → Transit → Destination). Detect Ebola risk using health vitals, ICD-10 medical codes, ML risk scoring, and steganography-based encrypted health passports.

**Primary Disease Context:** Ebola Virus Disease (EVD) — incubation 2–21 days, traveler may be infected but asymptomatic at departure.

**Three Checkpoints:**
- CP1: Origin airport (e.g., Nairobi, Kenya)
- CP2: Transit airport (e.g., Dubai International)
- CP3: Destination airport (e.g., Kempegowda, Bangalore, India)

**Two App Roles:**
- `TRAVELER` — passenger using the mobile app
- `AGENT` — airport health checkpoint staff

**Backend Responsibility:** All business logic, data persistence, health screening orchestration, ICD-10 compression, ML integration, steganography coordination, alerts, and admin functions.

**The steganography module (`app/steg/`) is referenced in this document but NOT implemented here. It is a restricted module handled separately. Leave its integration points as clearly marked stubs.**

---

## SECTION 1 — PROJECT SETUP & VIRTUAL ENVIRONMENT

### Step 1.1 — Create Project Root

Create the following directory structure. Create every folder and every `__init__.py` file listed:

```
aerohealth-sentinel/
└── backend/
    ├── app/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── config.py
    │   ├── dependencies.py
    │   │
    │   ├── routers/
    │   │   ├── __init__.py
    │   │   ├── auth.py
    │   │   ├── traveler.py
    │   │   ├── checkpoint.py
    │   │   ├── alerts.py
    │   │   ├── icd10.py
    │   │   ├── wearable.py
    │   │   ├── cases.py
    │   │   └── admin.py
    │   │
    │   ├── services/
    │   │   ├── __init__.py
    │   │   ├── auth_service.py
    │   │   ├── traveler_service.py
    │   │   ├── checkpoint_service.py
    │   │   ├── alert_service.py
    │   │   ├── icd10_service.py
    │   │   ├── wearable_service.py
    │   │   ├── case_service.py
    │   │   ├── admin_service.py
    │   │   ├── notification_service.py
    │   │   └── ml_integration_service.py
    │   │
    │   ├── models/
    │   │   ├── __init__.py
    │   │   └── db_models.py
    │   │
    │   ├── schemas/
    │   │   ├── __init__.py
    │   │   ├── auth_schemas.py
    │   │   ├── traveler_schemas.py
    │   │   ├── checkpoint_schemas.py
    │   │   ├── alert_schemas.py
    │   │   ├── icd10_schemas.py
    │   │   ├── wearable_schemas.py
    │   │   ├── case_schemas.py
    │   │   └── admin_schemas.py
    │   │
    │   ├── core/
    │   │   ├── __init__.py
    │   │   ├── database.py
    │   │   ├── redis_client.py
    │   │   ├── security.py
    │   │   ├── logging_config.py
    │   │   └── exceptions.py
    │   │
    │   ├── steg/
    │   │   ├── __init__.py
    │   │   └── steg_stub.py        ← STUB ONLY — real implementation handled separately
    │   │
    │   └── ml/
    │       ├── __init__.py
    │       └── ml_bridge.py        ← Wires intern's functions into the API
    │
    ├── alembic/
    │   ├── env.py
    │   └── versions/               ← Migration files go here (auto-generated)
    │
    ├── tests/
    │   ├── __init__.py
    │   ├── conftest.py
    │   ├── test_auth.py
    │   ├── test_checkpoint.py
    │   ├── test_icd10.py
    │   ├── test_alerts.py
    │   ├── test_wearable.py
    │   └── test_admin.py
    │
    ├── .env.example
    ├── .env                        ← Create this, never commit to git
    ├── .gitignore
    ├── alembic.ini
    ├── docker-compose.yml
    ├── Dockerfile
    └── requirements.txt
```

---

### Step 1.2 — Create Virtual Environment and Install All Packages

Run these commands in order inside the `backend/` directory:

```bash
cd backend
python3.11 -m venv venv
source venv/bin/activate           # Linux/Mac
# OR: venv\Scripts\activate        # Windows

pip install --upgrade pip

pip install \
  fastapi==0.111.0 \
  uvicorn[standard]==0.29.0 \
  gunicorn==22.0.0 \
  sqlalchemy[asyncio]==2.0.30 \
  alembic==1.13.1 \
  asyncpg==0.29.0 \
  pydantic==2.7.1 \
  pydantic-settings==2.2.1 \
  python-jose[cryptography]==3.3.0 \
  passlib[bcrypt]==1.7.4 \
  python-multipart==0.0.9 \
  redis==5.0.4 \
  celery[redis]==5.4.0 \
  httpx==0.27.0 \
  firebase-admin==6.5.0 \
  slowapi==0.1.9 \
  loguru==0.7.2 \
  python-dotenv==1.0.1 \
  Pillow==10.3.0 \
  stegano==0.9.9 \
  cryptography==42.0.7 \
  twilio==9.1.0 \
  pytest==8.2.0 \
  pytest-asyncio==0.23.6 \
  httpx==0.27.0 \
  faker==25.0.0 \
  numpy==1.26.4

pip freeze > requirements.txt
```

**Verification:**
```bash
python -c "import fastapi, sqlalchemy, pydantic, redis, celery, loguru, stegano, cryptography; print('ALL PACKAGES OK')"
```
Expected output: `ALL PACKAGES OK`

---

### Step 1.3 — Create `.env` and `.env.example`

Create `backend/.env` with this exact content (fill in real values):

```env
# Application
APP_NAME=AeroHealth Sentinel
APP_VERSION=1.0.0
DEBUG=True
SECRET_KEY=your-256-bit-secret-key-here-change-in-production
MASTER_STEG_SECRET=your-steganography-master-secret-never-share

# Database
DATABASE_URL=postgresql+asyncpg://aerohealth:aerohealth_pass@localhost:5432/aerohealth_db
DATABASE_SYNC_URL=postgresql://aerohealth:aerohealth_pass@localhost:5432/aerohealth_db

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# JWT
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
JWT_REFRESH_TOKEN_EXPIRE_DAYS=30

# Twilio OTP
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_PHONE_NUMBER=+1234567890
OTP_EXPIRE_MINUTES=5

# Firebase
FIREBASE_CREDENTIALS_PATH=firebase_credentials.json

# Internal Service Token (for steg endpoints)
INTERNAL_SERVICE_TOKEN=your-internal-service-token-here

# ML Module
ML_MODULE_ENABLED=True

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8081
```

Create `backend/.env.example` with the same content but all values replaced with placeholder strings like `your-value-here`.

Create `backend/.gitignore`:
```gitignore
venv/
__pycache__/
*.pyc
.env
*.pkl
firebase_credentials.json
*.log
.DS_Store
```

---

### Step 1.4 — Create `app/config.py`

```python
# app/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    # Application
    app_name: str = "AeroHealth Sentinel"
    app_version: str = "1.0.0"
    debug: bool = False
    secret_key: str
    master_steg_secret: str

    # Database
    database_url: str
    database_sync_url: str

    # Redis
    redis_url: str
    celery_broker_url: str
    celery_result_backend: str

    # JWT
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 1440
    jwt_refresh_token_expire_days: int = 30

    # Twilio
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_phone_number: str
    otp_expire_minutes: int = 5

    # Firebase
    firebase_credentials_path: str = "firebase_credentials.json"

    # Internal
    internal_service_token: str

    # ML
    ml_module_enabled: bool = True

    # Rate Limiting
    rate_limit_per_minute: int = 100

    # CORS
    allowed_origins: str = "http://localhost:3000"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
```

---

### Step 1.5 — Create `app/core/logging_config.py`

```python
# app/core/logging_config.py
import sys
from loguru import logger


def setup_logging():
    logger.remove()

    # Console logger — structured, colored
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — <level>{message}</level>",
        level="DEBUG",
        colorize=True,
    )

    # File logger — full audit trail
    logger.add(
        "logs/aerohealth_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} — {message}",
        level="INFO",
        serialize=False,
    )

    # Error logger — errors only
    logger.add(
        "logs/errors_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="90 days",
        compression="zip",
        level="ERROR",
    )

    return logger
```

---

### Step 1.6 — Create `app/core/exceptions.py`

```python
# app/core/exceptions.py
from fastapi import HTTPException, status


class AeroHealthException(Exception):
    """Base exception for AeroHealth Sentinel."""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class UnauthorizedException(HTTPException):
    def __init__(self, detail: str = "Not authenticated"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail,
                         headers={"WWW-Authenticate": "Bearer"})


class ForbiddenException(HTTPException):
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class NotFoundException(HTTPException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND,
                         detail=f"{resource} not found")


class BadRequestException(HTTPException):
    def __init__(self, detail: str = "Bad request"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ConflictException(HTTPException):
    def __init__(self, detail: str = "Resource already exists"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


class CheckpointException(AeroHealthException):
    """Raised when checkpoint processing fails."""
    pass


class SteganographyException(AeroHealthException):
    """Raised when steganography operations fail."""
    pass


class MLEngineException(AeroHealthException):
    """Raised when ML inference fails."""
    pass


class OTPException(AeroHealthException):
    """Raised for OTP-related errors."""
    pass
```

---

## SECTION 2 — DATABASE SETUP

### Step 2.1 — Create `app/core/database.py`

```python
# app/core/database.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings
from loguru import logger


# Async engine
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


async def get_db() -> AsyncSession:
    """Dependency: yields an async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()


async def init_db():
    """Create all tables on startup (use Alembic for production migrations)."""
    async with engine.begin() as conn:
        from app.models.db_models import Base as ModelBase
        await conn.run_sync(ModelBase.metadata.create_all)
    logger.info("Database tables initialized.")


async def close_db():
    """Close database connections on shutdown."""
    await engine.dispose()
    logger.info("Database connections closed.")
```

---

### Step 2.2 — Create `app/models/db_models.py`

Implement all 8 database tables as SQLAlchemy async models. Every table must have:
- `id` as UUID primary key (use `uuid.uuid4` as default)
- `created_at` timestamp with timezone, default = now
- Proper indexes on foreign keys and frequently queried columns

```python
# app/models/db_models.py
import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Float, Integer, Boolean, DateTime, Text,
    ForeignKey, Enum, JSON, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


def utcnow():
    return datetime.now(timezone.utc)


def new_uuid():
    return str(uuid.uuid4())


# ─────────────────────────────────────────────
# ENUMS
# ─────────────────────────────────────────────

class UserRole(str, enum.Enum):
    TRAVELER = "TRAVELER"
    AGENT = "AGENT"
    ADMIN = "ADMIN"


class RiskLevel(str, enum.Enum):
    GREEN = "GREEN"
    AMBER = "AMBER"
    RED = "RED"
    UNKNOWN = "UNKNOWN"


class SwabResult(str, enum.Enum):
    POSITIVE = "POS"
    NEGATIVE = "NEG"
    PENDING = "PENDING"


class CheckpointStatus(str, enum.Enum):
    CLEARED = "CLEARED"
    WATCH = "WATCH"
    FLAGGED = "FLAGGED"
    QUARANTINE = "QUARANTINE"


class AlertLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class CaseStatus(str, enum.Enum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    RESOLVED = "RESOLVED"
    ESCALATED = "ESCALATED"


# ─────────────────────────────────────────────
# TABLE 1: users
# ─────────────────────────────────────────────

class User(Base):
    """
    Core user accounts for both TRAVELER and AGENT roles.
    One user = one role. Separate accounts for traveler vs agent.
    """
    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    role = Column(Enum(UserRole), nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=True)

    # Traveler-specific fields
    passport_number = Column(String(50), nullable=True, index=True)
    pnr = Column(String(20), nullable=True, index=True)          # Passenger Name Record (flight booking ref)
    nationality = Column(String(100), nullable=True)
    age = Column(Integer, nullable=True)
    date_of_birth = Column(DateTime(timezone=True), nullable=True)

    # Agent-specific fields
    airport_code = Column(String(10), nullable=True)             # IATA airport code where agent is stationed
    agent_badge_id = Column(String(50), nullable=True)

    # Account state
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    fcm_token = Column(String(500), nullable=True)               # Firebase push notification token

    # Timestamps
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    health_records = relationship("HealthRecord", back_populates="traveler",
                                  foreign_keys="HealthRecord.traveler_id")
    steg_blobs = relationship("SteganographyBlob", back_populates="traveler")
    alerts_triggered = relationship("Alert", back_populates="traveler",
                                    foreign_keys="Alert.traveler_id")
    cases = relationship("Case", back_populates="traveler",
                         foreign_keys="Case.traveler_id")

    __table_args__ = (
        Index("ix_users_phone_role", "phone", "role"),
        Index("ix_users_passport_pnr", "passport_number", "pnr"),
    )


# ─────────────────────────────────────────────
# TABLE 2: checkpoints
# ─────────────────────────────────────────────

class Checkpoint(Base):
    """
    Geo-tagged checkpoint metadata.
    One row per physical airport checkpoint location.
    """
    __tablename__ = "checkpoints"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    airport_code = Column(String(10), nullable=False, unique=True)   # IATA: NBO, DXB, BLR
    airport_name = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    country_code = Column(String(5), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    who_outbreak_level = Column(Integer, default=0, nullable=False)  # 0-3: none/watch/alert/outbreak
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    # Relationships
    health_records = relationship("HealthRecord", back_populates="checkpoint_location")


# ─────────────────────────────────────────────
# TABLE 3: health_records
# ─────────────────────────────────────────────

class HealthRecord(Base):
    """
    Core health data table. One row per checkpoint screening per traveler.
    Append-only: never UPDATE existing records, only INSERT new ones.
    Immutable audit trail of all health screenings.
    """
    __tablename__ = "health_records"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    traveler_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    agent_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True, index=True)
    checkpoint_location_id = Column(UUID(as_uuid=False), ForeignKey("checkpoints.id"), nullable=True)
    checkpoint_number = Column(Integer, nullable=False)              # 1, 2, or 3
    airport_code = Column(String(10), nullable=False)

    # Vital signs
    temperature = Column(Float, nullable=False)                      # Celsius
    heart_rate = Column(Integer, nullable=False)                     # bpm
    respiration_rate = Column(Integer, nullable=True)                # breaths/min
    weight = Column(Float, nullable=True)                            # kg
    spo2 = Column(Float, nullable=True)                              # blood oxygen %

    # Symptoms (stored as JSON for flexibility)
    symptoms = Column(JSON, nullable=False, default=dict)
    # Expected format: {"fever": true, "fatigue": false, "myalgia": false,
    #                   "vomiting": false, "bleeding": false, "rash": false}

    # Test results
    swab_result = Column(Enum(SwabResult), default=SwabResult.PENDING, nullable=False)

    # ICD-10 data
    icd10_codes = Column(JSON, nullable=False, default=list)         # e.g. ["A98.4", "R50.9"]
    icd10_payload = Column(Text, nullable=True)                      # Compressed ICD-10 string

    # ML outputs
    risk_score = Column(Integer, nullable=True)                      # 0-100
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.UNKNOWN, nullable=False)
    ml_top_factors = Column(JSON, nullable=True)                     # SHAP feature importance
    anomaly_detected = Column(Boolean, default=False, nullable=False)
    anomaly_types = Column(JSON, nullable=True)

    # Clinical summary from LLM
    clinical_summary = Column(Text, nullable=True)
    clinical_headline = Column(String(300), nullable=True)

    # Checkpoint outcome
    status = Column(Enum(CheckpointStatus), default=CheckpointStatus.WATCH, nullable=False)
    agent_notes = Column(Text, nullable=True)

    # Geolocation at time of screening
    geo_latitude = Column(Float, nullable=True)
    geo_longitude = Column(Float, nullable=True)

    # Timestamps
    screened_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    # Relationships
    traveler = relationship("User", back_populates="health_records",
                            foreign_keys=[traveler_id])
    agent = relationship("User", foreign_keys=[agent_id])
    checkpoint_location = relationship("Checkpoint", back_populates="health_records")
    steg_blob = relationship("SteganographyBlob", back_populates="health_record",
                             uselist=False)

    __table_args__ = (
        Index("ix_health_records_traveler_checkpoint", "traveler_id", "checkpoint_number"),
        Index("ix_health_records_screened_at", "screened_at"),
        Index("ix_health_records_risk_level", "risk_level"),
    )


# ─────────────────────────────────────────────
# TABLE 4: steganography_blobs
# ─────────────────────────────────────────────

class SteganographyBlob(Base):
    """
    Tracks steganography photo metadata.
    The actual steg key is NEVER stored here — it is derived on-demand.
    Only the photo path and integrity hash are stored.
    """
    __tablename__ = "steganography_blobs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    traveler_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    health_record_id = Column(UUID(as_uuid=False), ForeignKey("health_records.id"),
                              nullable=False, unique=True)
    checkpoint_number = Column(Integer, nullable=False)

    photo_path = Column(String(500), nullable=False)                 # Path to PNG photo on server
    photo_hash = Column(String(64), nullable=False)                  # SHA-256 of photo for tamper detection
    steg_version = Column(String(10), default="1.0", nullable=False) # Steg schema version
    payload_length_bytes = Column(Integer, nullable=True)            # Size of embedded payload
    is_valid = Column(Boolean, default=True, nullable=False)         # Set to False if tamper detected

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    # Relationships
    traveler = relationship("User", back_populates="steg_blobs")
    health_record = relationship("HealthRecord", back_populates="steg_blob")


# ─────────────────────────────────────────────
# TABLE 5: alerts
# ─────────────────────────────────────────────

class Alert(Base):
    """
    All risk alerts generated by the system.
    Full audit trail — never deleted.
    """
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    traveler_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    health_record_id = Column(UUID(as_uuid=False), ForeignKey("health_records.id"), nullable=True)

    alert_level = Column(Enum(AlertLevel), nullable=False, index=True)
    alert_type = Column(String(100), nullable=False)                 # e.g., "TEMP_RISE", "SWAB_POSITIVE"
    message = Column(Text, nullable=False)

    # Source and destination
    triggered_at_checkpoint = Column(Integer, nullable=False)        # Checkpoint that triggered alert
    triggered_at_airport = Column(String(10), nullable=False)        # Airport IATA code
    notify_checkpoint = Column(Integer, nullable=True)               # Next checkpoint to notify
    notify_airport = Column(String(10), nullable=True)               # Next airport IATA code

    # State
    is_resolved = Column(Boolean, default=False, nullable=False)
    is_escalated = Column(Boolean, default=False, nullable=False)
    escalated_to = Column(String(200), nullable=True)                # e.g., "ICMR", "AIRPORT_HEALTH_AUTHORITY"

    # FCM push notification tracking
    fcm_sent = Column(Boolean, default=False, nullable=False)
    fcm_message_id = Column(String(200), nullable=True)

    triggered_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    # Relationships
    traveler = relationship("User", back_populates="alerts_triggered",
                            foreign_keys=[traveler_id])

    __table_args__ = (
        Index("ix_alerts_traveler_resolved", "traveler_id", "is_resolved"),
        Index("ix_alerts_triggered_at", "triggered_at"),
    )


# ─────────────────────────────────────────────
# TABLE 6: icd10_mappings
# ─────────────────────────────────────────────

class ICD10Mapping(Base):
    """
    Reference table for ICD-10 code lookup, compression, and severity scoring.
    Pre-seeded with Ebola-specific and general codes.
    """
    __tablename__ = "icd10_mappings"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    code = Column(String(20), unique=True, nullable=False, index=True)
    description = Column(String(500), nullable=False)
    short_description = Column(String(200), nullable=True)
    category = Column(String(100), nullable=True)                    # e.g., "hemorrhagic_fever", "symptoms"
    severity_weight = Column(Integer, default=0, nullable=False)     # 0-10: used in ML feature engineering
    is_ebola_relevant = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ─────────────────────────────────────────────
# TABLE 7: wearable_readings
# ─────────────────────────────────────────────

class WearableReading(Base):
    """
    Time-series wearable device data.
    For prototype: all data is simulated by the wearable simulation service.
    Schema is identical to what real wearable APIs would provide.
    """
    __tablename__ = "wearable_readings"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    traveler_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)

    device_id = Column(String(100), nullable=False)                  # Simulated device MAC address
    device_type = Column(String(100), default="SIMULATED_WEARABLE")

    heart_rate = Column(Integer, nullable=True)
    respiration_rate = Column(Float, nullable=True)
    skin_temperature = Column(Float, nullable=True)
    spo2 = Column(Float, nullable=True)
    steps = Column(Integer, nullable=True)
    activity_level = Column(String(50), nullable=True)               # RESTING, WALKING, ACTIVE

    is_simulated = Column(Boolean, default=True, nullable=False)
    recorded_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        Index("ix_wearable_traveler_time", "traveler_id", "recorded_at"),
    )


# ─────────────────────────────────────────────
# TABLE 8: audit_log
# ─────────────────────────────────────────────

class AuditLog(Base):
    """
    Immutable audit trail for all system actions.
    NEVER update or delete rows from this table.
    This is the forensic record of everything that happened in the system.
    """
    __tablename__ = "audit_log"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    actor_id = Column(UUID(as_uuid=False), nullable=True, index=True)  # User who performed the action
    actor_role = Column(String(50), nullable=True)
    action = Column(String(200), nullable=False, index=True)          # e.g., "CHECKPOINT_SUBMITTED", "ALERT_TRIGGERED"
    resource_type = Column(String(100), nullable=True)                # e.g., "HealthRecord", "Alert"
    resource_id = Column(String(200), nullable=True)
    metadata = Column(JSON, nullable=True)                            # Additional context
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    success = Column(Boolean, default=True, nullable=False)
    error_message = Column(Text, nullable=True)

    # Blockchain-sim: SHA-256 hash chain
    previous_hash = Column(String(64), nullable=True)                # Hash of previous audit row
    row_hash = Column(String(64), nullable=True)                     # SHA-256 of this row's content

    timestamp = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    __table_args__ = (
        Index("ix_audit_actor_action", "actor_id", "action"),
        Index("ix_audit_timestamp", "timestamp"),
    )


# ─────────────────────────────────────────────
# TABLE 9: cases
# ─────────────────────────────────────────────

class Case(Base):
    """
    Case management for RED and AMBER flagged travelers.
    Created automatically when a traveler hits RED risk level.
    """
    __tablename__ = "cases"

    id = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    case_number = Column(String(50), unique=True, nullable=False, index=True)  # e.g., "AHS-2025-00001"
    traveler_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    assigned_agent_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)

    status = Column(Enum(CaseStatus), default=CaseStatus.OPEN, nullable=False, index=True)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    final_diagnosis = Column(String(500), nullable=True)
    outcome = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)

    # Escalation
    escalated_to_authority = Column(String(200), nullable=True)
    escalation_timestamp = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    closed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    traveler = relationship("User", back_populates="cases", foreign_keys=[traveler_id])
    assigned_agent = relationship("User", foreign_keys=[assigned_agent_id])
```

---

### Step 2.3 — Configure Alembic

Create `backend/alembic.ini`:
```ini
[alembic]
script_location = alembic
prepend_sys_path = .
version_path_separator = os
sqlalchemy.url = driver://user:pass@localhost/dbname

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

Create `backend/alembic/env.py`:
```python
# alembic/env.py
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context
from app.config import settings
from app.models.db_models import Base

config = context.config
config.set_main_option("sqlalchemy.url", settings.database_sync_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata,
                      literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

**Run first migration:**
```bash
alembic revision --autogenerate -m "initial_schema"
alembic upgrade head
```

---

## SECTION 3 — REDIS SETUP

### Step 3.1 — Create `app/core/redis_client.py`

```python
# app/core/redis_client.py
import redis.asyncio as aioredis
from app.config import settings
from loguru import logger
from typing import Optional, Any
import json


redis_client: Optional[aioredis.Redis] = None


async def init_redis() -> None:
    global redis_client
    redis_client = aioredis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
        max_connections=20,
    )
    # Verify connection
    await redis_client.ping()
    logger.info("Redis connection established.")


async def close_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.close()
    logger.info("Redis connection closed.")


def get_redis() -> aioredis.Redis:
    if not redis_client:
        raise RuntimeError("Redis not initialized. Call init_redis() first.")
    return redis_client


# ─── Key helpers ───────────────────────────────────────────────────────

class RedisKeys:
    """Centralized Redis key patterns. TTLs in seconds."""

    # OTP: 5 minutes
    OTP_KEY = "otp:{phone}"
    OTP_TTL = 60 * 5

    # OTP attempt counter: 15 minutes
    OTP_ATTEMPTS_KEY = "otp_attempts:{phone}"
    OTP_ATTEMPTS_TTL = 60 * 15
    OTP_MAX_ATTEMPTS = 5

    # Active session: 24 hours
    SESSION_KEY = "session:{user_id}"
    SESSION_TTL = 60 * 60 * 24

    # Live wearable data: 30 seconds (refreshed by simulation)
    WEARABLE_LIVE_KEY = "wearable:live:{device_id}"
    WEARABLE_LIVE_TTL = 30

    # Pending alerts for next checkpoint: until resolved
    ALERT_PENDING_KEY = "alert:pending:{traveler_id}"
    ALERT_PENDING_TTL = 60 * 60 * 72   # 72 hours

    # Rate limiting: 1 minute window
    RATE_LIMIT_KEY = "rate:{ip}:{endpoint}"
    RATE_LIMIT_TTL = 60

    # Temporary steg key (during active session only): 10 minutes
    STEG_KEY_TEMP = "steg:key_temp:{traveler_id}"
    STEG_KEY_TEMP_TTL = 60 * 10

    # Checkpoint session (active screening): 2 hours
    CHECKPOINT_SESSION_KEY = "checkpoint:session:{traveler_id}"
    CHECKPOINT_SESSION_TTL = 60 * 60 * 2

    @staticmethod
    def otp(phone: str) -> str:
        return RedisKeys.OTP_KEY.format(phone=phone)

    @staticmethod
    def otp_attempts(phone: str) -> str:
        return RedisKeys.OTP_ATTEMPTS_KEY.format(phone=phone)

    @staticmethod
    def session(user_id: str) -> str:
        return RedisKeys.SESSION_KEY.format(user_id=user_id)

    @staticmethod
    def wearable_live(device_id: str) -> str:
        return RedisKeys.WEARABLE_LIVE_KEY.format(device_id=device_id)

    @staticmethod
    def alert_pending(traveler_id: str) -> str:
        return RedisKeys.ALERT_PENDING_KEY.format(traveler_id=traveler_id)

    @staticmethod
    def steg_key_temp(traveler_id: str) -> str:
        return RedisKeys.STEG_KEY_TEMP.format(traveler_id=traveler_id)

    @staticmethod
    def checkpoint_session(traveler_id: str) -> str:
        return RedisKeys.CHECKPOINT_SESSION_KEY.format(traveler_id=traveler_id)


# ─── Redis helper functions ────────────────────────────────────────────

async def redis_set(key: str, value: Any, ttl: int, r: aioredis.Redis = None) -> bool:
    """Set a key with TTL. Value is JSON-serialized if not a string."""
    client = r or get_redis()
    if not isinstance(value, str):
        value = json.dumps(value)
    return await client.setex(key, ttl, value)


async def redis_get(key: str, r: aioredis.Redis = None) -> Optional[Any]:
    """Get a key. Returns parsed JSON if value is JSON, else raw string."""
    client = r or get_redis()
    value = await client.get(key)
    if value is None:
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return value


async def redis_delete(key: str, r: aioredis.Redis = None) -> int:
    """Delete a key. Returns number of keys deleted."""
    client = r or get_redis()
    return await client.delete(key)


async def redis_incr(key: str, ttl: int, r: aioredis.Redis = None) -> int:
    """Increment a counter key. Sets TTL if key is new."""
    client = r or get_redis()
    pipe = client.pipeline()
    await pipe.incr(key)
    await pipe.expire(key, ttl)
    results = await pipe.execute()
    return results[0]
```

---

## SECTION 4 — AUTHENTICATION SYSTEM

### Step 4.1 — Create `app/core/security.py`

```python
# app/core/security.py
import hashlib
import hmac
import random
import string
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import settings
from loguru import logger


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ─── Password utilities ────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ─── OTP utilities ────────────────────────────────────────────────────

def generate_otp(length: int = 6) -> str:
    """Generate a secure numeric OTP."""
    return ''.join(random.choices(string.digits, k=length))


# ─── JWT utilities ────────────────────────────────────────────────────

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.jwt_access_token_expire_minutes)
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError as e:
        logger.warning(f"JWT decode failed: {e}")
        return None


# ─── Internal service token ────────────────────────────────────────────

def verify_internal_token(token: str) -> bool:
    """Verify internal service-to-service token (used by steg endpoints)."""
    return hmac.compare_digest(token, settings.internal_service_token)


# ─── Audit hash chain ─────────────────────────────────────────────────

def compute_row_hash(row_data: dict) -> str:
    """Compute SHA-256 hash of a dict for audit log chain."""
    content = str(sorted(row_data.items())).encode("utf-8")
    return hashlib.sha256(content).hexdigest()
```

---

### Step 4.2 — Create `app/schemas/auth_schemas.py`

```python
# app/schemas/auth_schemas.py
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re


class RegisterRequest(BaseModel):
    phone: str = Field(..., description="Phone number in E.164 format: +91XXXXXXXXXX")
    full_name: str = Field(..., min_length=2, max_length=200)
    role: str = Field(..., description="TRAVELER or AGENT")
    email: Optional[str] = None

    # Traveler-specific
    passport_number: Optional[str] = None
    pnr: Optional[str] = Field(None, description="Passenger Name Record — flight booking reference")
    nationality: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=120)

    # Agent-specific
    airport_code: Optional[str] = Field(None, min_length=3, max_length=4,
                                         description="IATA airport code e.g. BLR")
    agent_badge_id: Optional[str] = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        if not re.match(r"^\+[1-9]\d{6,14}$", v):
            raise ValueError("Phone must be in E.164 format: +CountryCodeNumber")
        return v

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        if v not in ("TRAVELER", "AGENT"):
            raise ValueError("Role must be TRAVELER or AGENT")
        return v


class OTPSendRequest(BaseModel):
    phone: str


class OTPVerifyRequest(BaseModel):
    phone: str
    otp: str = Field(..., min_length=6, max_length=6)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: str
    role: str
    full_name: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserProfileResponse(BaseModel):
    id: str
    role: str
    phone: str
    full_name: str
    email: Optional[str]
    passport_number: Optional[str]
    pnr: Optional[str]
    airport_code: Optional[str]
    is_verified: bool
    created_at: str

    class Config:
        from_attributes = True
```

---

### Step 4.3 — Create `app/services/auth_service.py`

```python
# app/services/auth_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.db_models import User, UserRole, AuditLog
from app.schemas.auth_schemas import RegisterRequest, TokenResponse
from app.core.security import (
    generate_otp, create_access_token, create_refresh_token,
    decode_token, compute_row_hash
)
from app.core.redis_client import RedisKeys, redis_set, redis_get, redis_delete, redis_incr
from app.core.exceptions import (
    ConflictException, BadRequestException, UnauthorizedException, OTPException
)
from app.config import settings
from loguru import logger
from datetime import datetime, timezone
from twilio.rest import Client as TwilioClient
from typing import Optional


class AuthService:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─── Register ─────────────────────────────────────────────────────

    async def register_user(self, data: RegisterRequest) -> User:
        """
        Register a new user (Traveler or Agent).
        Checks for duplicate phone number.
        Does NOT send OTP here — call send_otp() after registration.
        """
        # Check duplicate
        existing = await self.db.execute(
            select(User).where(User.phone == data.phone)
        )
        if existing.scalar_one_or_none():
            raise ConflictException(f"Phone number {data.phone} is already registered.")

        role = UserRole(data.role)

        user = User(
            role=role,
            phone=data.phone,
            full_name=data.full_name,
            email=data.email,
            passport_number=data.passport_number,
            pnr=data.pnr,
            nationality=data.nationality,
            age=data.age,
            airport_code=data.airport_code,
            agent_badge_id=data.agent_badge_id,
            is_active=True,
            is_verified=False,
        )
        self.db.add(user)
        await self.db.flush()

        await self._log_audit(
            actor_id=str(user.id),
            actor_role=role.value,
            action="USER_REGISTERED",
            resource_type="User",
            resource_id=str(user.id),
            metadata={"phone": data.phone, "role": role.value},
        )

        logger.info(f"User registered: {user.id} | role={role.value} | phone={data.phone}")
        return user

    # ─── OTP Send ─────────────────────────────────────────────────────

    async def send_otp(self, phone: str) -> bool:
        """
        Generate OTP, store in Redis, send via Twilio SMS.
        Enforces max 5 attempts per 15 minutes per phone number.
        """
        # Check attempt limit
        attempts = await redis_incr(
            RedisKeys.otp_attempts(phone),
            RedisKeys.OTP_ATTEMPTS_TTL
        )
        if attempts > RedisKeys.OTP_MAX_ATTEMPTS:
            raise OTPException(
                f"Too many OTP requests. Try again in 15 minutes.",
                status_code=429
            )

        otp = generate_otp()
        await redis_set(RedisKeys.otp(phone), otp, RedisKeys.OTP_TTL)

        # Send via Twilio
        try:
            client = TwilioClient(settings.twilio_account_sid, settings.twilio_auth_token)
            client.messages.create(
                body=f"AeroHealth Sentinel OTP: {otp}. Valid for {settings.otp_expire_minutes} minutes.",
                from_=settings.twilio_phone_number,
                to=phone,
            )
            logger.info(f"OTP sent to {phone}")
            return True
        except Exception as e:
            logger.error(f"Twilio OTP send failed for {phone}: {e}")
            # For prototype/testing: log OTP to console instead of failing
            logger.warning(f"PROTOTYPE MODE — OTP for {phone}: {otp}")
            return True

    # ─── OTP Verify ───────────────────────────────────────────────────

    async def verify_otp_and_login(self, phone: str, otp: str) -> TokenResponse:
        """
        Verify OTP against Redis store.
        On success: mark user verified, issue JWT access + refresh tokens.
        On failure: increment attempt counter.
        """
        stored_otp = await redis_get(RedisKeys.otp(phone))

        if not stored_otp:
            raise OTPException("OTP expired or not found. Request a new one.", status_code=400)

        if stored_otp != otp:
            raise OTPException("Invalid OTP.", status_code=400)

        # OTP valid — delete it (one-time use)
        await redis_delete(RedisKeys.otp(phone))
        await redis_delete(RedisKeys.otp_attempts(phone))

        # Fetch user
        result = await self.db.execute(select(User).where(User.phone == phone))
        user = result.scalar_one_or_none()
        if not user:
            raise UnauthorizedException("User not found. Please register first.")
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated.")

        # Mark verified
        user.is_verified = True
        user.last_login = datetime.now(timezone.utc)
        await self.db.flush()

        # Issue tokens
        token_data = {
            "sub": str(user.id),
            "role": user.role.value,
            "phone": user.phone,
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        await self._log_audit(
            actor_id=str(user.id),
            actor_role=user.role.value,
            action="USER_LOGIN",
            resource_type="User",
            resource_id=str(user.id),
        )

        logger.info(f"User logged in: {user.id} | role={user.role.value}")
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user_id=str(user.id),
            role=user.role.value,
            full_name=user.full_name,
        )

    # ─── Token refresh ─────────────────────────────────────────────────

    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid or expired refresh token.")

        user_id = payload.get("sub")
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise UnauthorizedException("User not found or deactivated.")

        token_data = {"sub": str(user.id), "role": user.role.value, "phone": user.phone}
        new_access = create_access_token(token_data)
        new_refresh = create_refresh_token(token_data)

        return TokenResponse(
            access_token=new_access,
            refresh_token=new_refresh,
            user_id=str(user.id),
            role=user.role.value,
            full_name=user.full_name,
        )

    # ─── Audit log helper ──────────────────────────────────────────────

    async def _log_audit(self, actor_id: str, actor_role: str, action: str,
                          resource_type: str = None, resource_id: str = None,
                          metadata: dict = None, success: bool = True):
        row_data = {
            "actor_id": actor_id, "action": action,
            "resource_id": resource_id, "timestamp": str(datetime.now(timezone.utc))
        }
        log = AuditLog(
            actor_id=actor_id, actor_role=actor_role,
            action=action, resource_type=resource_type,
            resource_id=resource_id, metadata=metadata,
            success=success, row_hash=compute_row_hash(row_data),
        )
        self.db.add(log)
```

---

### Step 4.4 — Create `app/dependencies.py`

```python
# app/dependencies.py
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import decode_token, verify_internal_token
from app.models.db_models import User, UserRole
from app.core.exceptions import UnauthorizedException, ForbiddenException
from typing import Optional

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Dependency: decode JWT and return the current authenticated user."""
    payload = decode_token(credentials.credentials)
    if not payload:
        raise UnauthorizedException("Invalid or expired token.")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token missing user ID.")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or deactivated.")

    return user


async def require_traveler(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: user must have TRAVELER role."""
    if current_user.role != UserRole.TRAVELER:
        raise ForbiddenException("This endpoint is for travelers only.")
    return current_user


async def require_agent(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: user must have AGENT role."""
    if current_user.role != UserRole.AGENT:
        raise ForbiddenException("This endpoint is for agents only.")
    return current_user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency: user must have ADMIN role."""
    if current_user.role != UserRole.ADMIN:
        raise ForbiddenException("Admin access required.")
    return current_user


async def require_internal_token(x_internal_token: str = Header(...)) -> bool:
    """Dependency: validates internal service-to-service token (for steg endpoints)."""
    if not verify_internal_token(x_internal_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Invalid internal service token.")
    return True
```

---

### Step 4.5 — Create `app/routers/auth.py`

```python
# app/routers/auth.py
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.auth_service import AuthService
from app.schemas.auth_schemas import (
    RegisterRequest, OTPSendRequest, OTPVerifyRequest,
    TokenResponse, RefreshTokenRequest, UserProfileResponse
)
from app.dependencies import get_current_user
from app.models.db_models import User
from loguru import logger

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=dict, status_code=201)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user account.
    Role must be TRAVELER or AGENT.
    After registration, call /auth/otp/send to get OTP, then /auth/otp/verify to login.
    """
    service = AuthService(db)
    user = await service.register_user(data)
    return {"message": "Registration successful. Please verify your phone with OTP.",
            "user_id": str(user.id)}


@router.post("/otp/send", response_model=dict)
async def send_otp(
    data: OTPSendRequest,
    db: AsyncSession = Depends(get_db),
):
    """Send a 6-digit OTP to the given phone number via SMS."""
    service = AuthService(db)
    await service.send_otp(data.phone)
    return {"message": "OTP sent successfully."}


@router.post("/otp/verify", response_model=TokenResponse)
async def verify_otp(
    data: OTPVerifyRequest,
    db: AsyncSession = Depends(get_db),
):
    """Verify OTP and receive JWT access + refresh tokens."""
    service = AuthService(db)
    return await service.verify_otp_and_login(data.phone, data.otp)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """Exchange a refresh token for a new access token."""
    service = AuthService(db)
    return await service.refresh_access_token(data.refresh_token)


@router.get("/me", response_model=UserProfileResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get the authenticated user's profile."""
    return UserProfileResponse(
        id=str(current_user.id),
        role=current_user.role.value,
        phone=current_user.phone,
        full_name=current_user.full_name,
        email=current_user.email,
        passport_number=current_user.passport_number,
        pnr=current_user.pnr,
        airport_code=current_user.airport_code,
        is_verified=current_user.is_verified,
        created_at=current_user.created_at.isoformat(),
    )
```

---

## SECTION 5 — ICD-10 ENGINE

### Step 5.1 — Create `app/services/icd10_service.py`

```python
# app/services/icd10_service.py
"""
ICD-10 Medical Data Compression Engine.
Converts full clinical data into a compact, standardized ICD-10 payload string
that is small enough to be embedded in a photograph via steganography.

Payload format:
VERSION:1|PNR:{pnr}|UID:{uid}|GEO:{lat},{lon}|AIRPORT:{code}|TS:{unix_ts}
|ICD:{code1},{code2}|VITALS:T:{temp},HR:{hr},RR:{rr},W:{weight}
|SWAB:{swab}|STATUS:{status}|AGENT:{agent_id}|SIG:{hmac_signature}
"""
import hashlib
import hmac
import time
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.db_models import ICD10Mapping
from app.config import settings
from loguru import logger


# ─── Static ICD-10 reference data ─────────────────────────────────────
# Pre-loaded Ebola-specific codes. Full lookup uses DB.

EBOLA_ICD10_CODES: Dict[str, Dict] = {
    "A98.4": {"description": "Ebola virus disease", "severity": 10, "ebola_relevant": True},
    "A99":   {"description": "Unspecified viral hemorrhagic fever", "severity": 8, "ebola_relevant": True},
    "R58":   {"description": "Hemorrhage not elsewhere classified", "severity": 8, "ebola_relevant": True},
    "R50.9": {"description": "Fever, unspecified", "severity": 4, "ebola_relevant": True},
    "R11.10":{"description": "Vomiting, unspecified", "severity": 3, "ebola_relevant": True},
    "R53.83":{"description": "Fatigue", "severity": 2, "ebola_relevant": True},
    "M79.3": {"description": "Myalgia (muscle pain)", "severity": 3, "ebola_relevant": True},
    "R68.89":{"description": "Other specified general symptoms", "severity": 1, "ebola_relevant": False},
    "Z02.89":{"description": "Fit-to-fly administrative encounter", "severity": 0, "ebola_relevant": False},
    "Z77.098":{"description": "Contact with viral hemorrhagic fevers", "severity": 5, "ebola_relevant": True},
}


class ICD10Service:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─── Compress ─────────────────────────────────────────────────────

    def compress(
        self,
        traveler_id: str,
        pnr: str,
        airport_code: str,
        checkpoint_number: int,
        temperature: float,
        heart_rate: int,
        respiration_rate: Optional[int],
        weight: Optional[float],
        swab_result: str,
        icd10_codes: List[str],
        status: str,
        agent_id: Optional[str],
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
    ) -> str:
        """
        Compress all health data into a single pipe-delimited ICD-10 payload string.
        This string is what gets encrypted and hidden in the traveler's photo.

        Returns: A compact string under 1KB.
        """
        timestamp = int(time.time())
        geo = f"{latitude:.4f},{longitude:.4f}" if latitude and longitude else "0,0"
        codes_str = ",".join(icd10_codes) if icd10_codes else ""
        vitals = f"T:{temperature},HR:{heart_rate},RR:{respiration_rate or 0},W:{weight or 0}"

        # Build payload (without signature)
        payload_body = (
            f"VERSION:1"
            f"|PNR:{pnr}"
            f"|UID:{traveler_id}"
            f"|CP:{checkpoint_number}"
            f"|GEO:{geo}"
            f"|AIRPORT:{airport_code}"
            f"|TS:{timestamp}"
            f"|ICD:{codes_str}"
            f"|VITALS:{vitals}"
            f"|SWAB:{swab_result}"
            f"|STATUS:{status}"
            f"|AGENT:{agent_id or 'SYSTEM'}"
        )

        # Append HMAC signature
        sig = self._sign_payload(payload_body)
        full_payload = f"{payload_body}|SIG:{sig}"

        logger.debug(f"ICD-10 compressed payload ({len(full_payload)} bytes): {full_payload[:80]}...")
        return full_payload

    # ─── Expand ───────────────────────────────────────────────────────

    def expand(self, payload: str) -> Dict[str, Any]:
        """
        Expand a compressed ICD-10 payload string back to a structured dict.
        Verifies HMAC signature before returning data.

        Returns: Dict with all health fields.
        Raises: ValueError if signature invalid or payload malformed.
        """
        try:
            parts = {}
            for segment in payload.split("|"):
                if ":" in segment:
                    key, value = segment.split(":", 1)
                    parts[key] = value

            # Verify signature
            sig = parts.pop("SIG", None)
            payload_body = "|".join(f"{k}:{v}" for k, v in parts.items())
            expected_sig = self._sign_payload(payload_body)

            if not hmac.compare_digest(sig or "", expected_sig):
                raise ValueError("Payload signature verification failed — data may be tampered.")

            # Parse vitals
            vitals_str = parts.get("VITALS", "")
            vitals = {}
            for item in vitals_str.split(","):
                if ":" in item:
                    k, v = item.split(":")
                    vitals[k] = v

            # Parse ICD codes
            icd_str = parts.get("ICD", "")
            icd_codes = [c.strip() for c in icd_str.split(",") if c.strip()]

            # Enrich ICD codes with descriptions
            enriched_codes = []
            for code in icd_codes:
                info = EBOLA_ICD10_CODES.get(code, {})
                enriched_codes.append({
                    "code": code,
                    "description": info.get("description", "Unknown code"),
                    "severity_weight": info.get("severity", 0),
                    "ebola_relevant": info.get("ebola_relevant", False),
                })

            return {
                "version": parts.get("VERSION"),
                "pnr": parts.get("PNR"),
                "traveler_id": parts.get("UID"),
                "checkpoint_number": int(parts.get("CP", 0)),
                "geolocation": parts.get("GEO"),
                "airport_code": parts.get("AIRPORT"),
                "timestamp": int(parts.get("TS", 0)),
                "icd10_codes": icd_codes,
                "icd10_enriched": enriched_codes,
                "vitals": {
                    "temperature": float(vitals.get("T", 0)),
                    "heart_rate": int(vitals.get("HR", 0)),
                    "respiration_rate": int(vitals.get("RR", 0)),
                    "weight": float(vitals.get("W", 0)),
                },
                "swab_result": parts.get("SWAB"),
                "status": parts.get("STATUS"),
                "agent_id": parts.get("AGENT"),
                "icd10_severity_total": sum(
                    EBOLA_ICD10_CODES.get(c, {}).get("severity", 0) for c in icd_codes
                ),
                "signature_valid": True,
            }

        except ValueError:
            raise
        except Exception as e:
            raise ValueError(f"Failed to expand ICD-10 payload: {e}")

    # ─── Lookup ───────────────────────────────────────────────────────

    def get_code_info(self, code: str) -> Dict:
        """Return description and severity for an ICD-10 code."""
        return EBOLA_ICD10_CODES.get(code, {
            "description": f"Unknown code: {code}",
            "severity": 0,
            "ebola_relevant": False
        })

    def get_severity_total(self, codes: List[str]) -> int:
        """Sum severity weights for a list of ICD-10 codes."""
        return sum(EBOLA_ICD10_CODES.get(c, {}).get("severity", 0) for c in codes)

    def symptoms_to_icd10(self, symptoms: dict, temperature: float) -> List[str]:
        """
        Convert a symptoms dict to a list of ICD-10 codes.
        Used to auto-populate ICD codes from symptom checklist.
        """
        codes = []
        if temperature >= 38.5:
            codes.append("A98.4")          # Suspected Ebola
        elif temperature >= 37.5:
            codes.append("R50.9")          # Fever

        if symptoms.get("fever"):
            if "R50.9" not in codes:
                codes.append("R50.9")
        if symptoms.get("fatigue"):
            codes.append("R53.83")
        if symptoms.get("myalgia"):
            codes.append("M79.3")
        if symptoms.get("vomiting"):
            codes.append("R11.10")
        if symptoms.get("bleeding"):
            codes.append("R58")
            if "A98.4" not in codes:
                codes.append("A99")       # Hemorrhagic fever

        return list(dict.fromkeys(codes))  # Remove duplicates, preserve order

    # ─── HMAC signature ────────────────────────────────────────────────

    def _sign_payload(self, payload_body: str) -> str:
        """Sign the payload body with HMAC-SHA256 using the master secret."""
        key = settings.master_steg_secret.encode("utf-8")
        msg = payload_body.encode("utf-8")
        return hmac.new(key, msg, hashlib.sha256).hexdigest()[:16]  # Short sig for space efficiency
```

---

### Step 5.2 — Create `app/routers/icd10.py`

```python
# app/routers/icd10.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.icd10_service import ICD10Service
from app.dependencies import get_current_user
from app.models.db_models import User
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/icd10", tags=["ICD-10 Engine"])


class CompressRequest(BaseModel):
    traveler_id: str
    pnr: str
    airport_code: str
    checkpoint_number: int
    temperature: float
    heart_rate: int
    respiration_rate: Optional[int] = None
    weight: Optional[float] = None
    swab_result: str
    icd10_codes: List[str]
    status: str
    agent_id: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class ExpandRequest(BaseModel):
    payload: str


class SymptomsToICD10Request(BaseModel):
    symptoms: dict
    temperature: float


@router.post("/compress")
async def compress_to_icd10(
    data: CompressRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Compress health data to ICD-10 payload string for steganography embedding."""
    service = ICD10Service(db)
    payload = service.compress(
        traveler_id=data.traveler_id, pnr=data.pnr,
        airport_code=data.airport_code, checkpoint_number=data.checkpoint_number,
        temperature=data.temperature, heart_rate=data.heart_rate,
        respiration_rate=data.respiration_rate, weight=data.weight,
        swab_result=data.swab_result, icd10_codes=data.icd10_codes,
        status=data.status, agent_id=data.agent_id,
        latitude=data.latitude, longitude=data.longitude,
    )
    return {"payload": payload, "length_bytes": len(payload)}


@router.post("/expand")
async def expand_from_icd10(
    data: ExpandRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Expand an ICD-10 payload string back to full structured health data."""
    service = ICD10Service(db)
    expanded = service.expand(data.payload)
    return expanded


@router.post("/symptoms-to-codes")
async def symptoms_to_icd10_codes(
    data: SymptomsToICD10Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Convert a symptom checklist to ICD-10 codes."""
    service = ICD10Service(db)
    codes = service.symptoms_to_icd10(data.symptoms, data.temperature)
    enriched = [service.get_code_info(c) | {"code": c} for c in codes]
    return {"icd10_codes": codes, "enriched": enriched,
            "severity_total": service.get_severity_total(codes)}
```

---

## SECTION 6 — CHECKPOINT ORCHESTRATION

### Step 6.1 — Create Checkpoint Schemas `app/schemas/checkpoint_schemas.py`

```python
# app/schemas/checkpoint_schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class SymptomsInput(BaseModel):
    fever: bool = False
    fatigue: bool = False
    myalgia: bool = False       # muscle pain
    vomiting: bool = False
    bleeding: bool = False
    rash: bool = False


class CheckpointInitiateRequest(BaseModel):
    """Agent initiates a checkpoint session by scanning the traveler's QR."""
    traveler_id: str
    checkpoint_number: int = Field(..., ge=1, le=3)
    airport_code: str


class CheckpointSubmitRequest(BaseModel):
    """Agent submits the health screening data after examination."""
    traveler_id: str
    checkpoint_number: int = Field(..., ge=1, le=3)
    airport_code: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    # Vitals
    temperature: float = Field(..., ge=30.0, le=45.0)
    heart_rate: int = Field(..., ge=20, le=250)
    respiration_rate: Optional[int] = Field(None, ge=4, le=60)
    weight: Optional[float] = Field(None, ge=10.0, le=300.0)
    spo2: Optional[float] = Field(None, ge=50.0, le=100.0)

    # Symptoms
    symptoms: SymptomsInput

    # Test results
    swab_result: str = "PENDING"    # POS / NEG / PENDING

    # Optional overrides
    icd10_codes_override: Optional[List[str]] = None    # Agent can add specific codes
    agent_notes: Optional[str] = None


class CheckpointResponse(BaseModel):
    success: bool
    health_record_id: str
    risk_score: Optional[int]
    risk_level: str
    status: str
    clinical_headline: Optional[str]
    clinical_summary: Optional[str]
    top_factors: Optional[List[Dict]]
    alert_triggered: bool
    message: str


class JourneyResponse(BaseModel):
    traveler_id: str
    traveler_name: str
    pnr: Optional[str]
    checkpoints_completed: int
    current_risk_level: str
    checkpoints: List[Dict[str, Any]]
```

---

### Step 6.2 — Create `app/services/checkpoint_service.py`

```python
# app/services/checkpoint_service.py
"""
Checkpoint Orchestration Service.
This is the CORE ENGINE of AeroHealth Sentinel.
Coordinates: health data → ICD-10 compression → ML scoring → steg trigger → alert.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models.db_models import (
    User, HealthRecord, Alert, Case, AuditLog,
    CheckpointStatus, RiskLevel, AlertLevel, CaseStatus, SwabResult
)
from app.schemas.checkpoint_schemas import CheckpointSubmitRequest, CheckpointResponse
from app.services.icd10_service import ICD10Service
from app.services.alert_service import AlertService
from app.services.case_service import CaseService
from app.ml.ml_bridge import MLBridge
from app.steg.steg_stub import StegStub
from app.core.redis_client import RedisKeys, redis_set, redis_get, redis_delete
from app.core.exceptions import NotFoundException, CheckpointException
from app.core.security import compute_row_hash
from loguru import logger
from datetime import datetime, timezone
from typing import Optional, List, Dict


class CheckpointService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.icd10 = ICD10Service(db)
        self.alert_service = AlertService(db)
        self.case_service = CaseService(db)
        self.ml = MLBridge()
        self.steg = StegStub()

    # ─── Submit checkpoint ─────────────────────────────────────────────

    async def submit_checkpoint(
        self,
        data: CheckpointSubmitRequest,
        agent_id: str,
    ) -> CheckpointResponse:
        """
        Full checkpoint submission flow:
        1. Validate traveler exists
        2. Build ICD-10 codes from symptoms
        3. Compress to ICD-10 payload
        4. Fetch full journey history
        5. Run ML risk scoring
        6. Run trend analysis
        7. Run anomaly detection
        8. Generate clinical summary (LLM)
        9. Determine checkpoint status
        10. Save health record to DB
        11. Trigger steg embedding (stub)
        12. Trigger alerts if AMBER/RED
        13. Auto-create case if RED
        14. Log to audit trail
        """

        logger.info(f"Checkpoint {data.checkpoint_number} submission: traveler={data.traveler_id} airport={data.airport_code}")

        # ── Step 1: Validate traveler ──────────────────────────────────
        result = await self.db.execute(
            select(User).where(User.id == data.traveler_id)
        )
        traveler = result.scalar_one_or_none()
        if not traveler:
            raise NotFoundException("Traveler")

        # ── Step 2: Build ICD-10 codes ─────────────────────────────────
        icd10_codes = data.icd10_codes_override or self.icd10.symptoms_to_icd10(
            symptoms=data.symptoms.model_dump(),
            temperature=data.temperature,
        )

        # Immediate RED override: positive swab always forces RED
        swab_is_positive = data.swab_result == "POS"

        # ── Step 3: Compress to ICD-10 payload ─────────────────────────
        icd10_payload = self.icd10.compress(
            traveler_id=data.traveler_id,
            pnr=traveler.pnr or "UNKNOWN",
            airport_code=data.airport_code,
            checkpoint_number=data.checkpoint_number,
            temperature=data.temperature,
            heart_rate=data.heart_rate,
            respiration_rate=data.respiration_rate,
            weight=data.weight,
            swab_result=data.swab_result,
            icd10_codes=icd10_codes,
            status="PENDING",                           # Will be updated after ML
            agent_id=agent_id,
            latitude=data.latitude,
            longitude=data.longitude,
        )

        # ── Step 4: Fetch full journey history ─────────────────────────
        journey = await self._build_journey_object(
            traveler_id=data.traveler_id,
            current_data=data,
            icd10_codes=icd10_codes,
        )

        # ── Step 5-8: ML scoring (via bridge — calls intern's functions) ──
        ml_result = await self.ml.full_assessment(journey)

        # Apply swab override
        if swab_is_positive:
            ml_result["risk_level"] = "RED"
            ml_result["risk_score"] = 100
            ml_result["override_red"] = True
            ml_result["clinical_headline"] = "CRITICAL — Positive swab result. Immediate isolation required."

        risk_level = RiskLevel(ml_result.get("risk_level", "UNKNOWN"))
        risk_score = ml_result.get("risk_score", 0)

        # ── Step 9: Determine checkpoint status ────────────────────────
        status_map = {
            RiskLevel.GREEN: CheckpointStatus.CLEARED,
            RiskLevel.AMBER: CheckpointStatus.WATCH,
            RiskLevel.RED: CheckpointStatus.QUARANTINE,
            RiskLevel.UNKNOWN: CheckpointStatus.WATCH,
        }
        checkpoint_status = status_map[risk_level]

        # ── Step 10: Save health record ────────────────────────────────
        health_record = HealthRecord(
            traveler_id=data.traveler_id,
            agent_id=agent_id,
            checkpoint_number=data.checkpoint_number,
            airport_code=data.airport_code,
            temperature=data.temperature,
            heart_rate=data.heart_rate,
            respiration_rate=data.respiration_rate,
            weight=data.weight,
            spo2=data.spo2,
            symptoms=data.symptoms.model_dump(),
            swab_result=SwabResult(data.swab_result),
            icd10_codes=icd10_codes,
            icd10_payload=icd10_payload,
            risk_score=risk_score,
            risk_level=risk_level,
            ml_top_factors=ml_result.get("top_factors"),
            anomaly_detected=ml_result.get("anomaly", {}).get("is_anomaly", False),
            anomaly_types=ml_result.get("anomaly", {}).get("anomaly_types"),
            clinical_summary=ml_result.get("clinical_summary", {}).get("summary"),
            clinical_headline=ml_result.get("clinical_summary", {}).get("headline"),
            status=checkpoint_status,
            agent_notes=data.agent_notes,
            geo_latitude=data.latitude,
            geo_longitude=data.longitude,
            screened_at=datetime.now(timezone.utc),
        )
        self.db.add(health_record)
        await self.db.flush()

        # ── Step 11: Trigger steg embedding (stub) ─────────────────────
        # Steg module is handled separately. This calls the stub which returns a placeholder.
        steg_result = await self.steg.trigger_embed(
            traveler_id=data.traveler_id,
            health_record_id=str(health_record.id),
            icd10_payload=icd10_payload,
            pnr=traveler.pnr or "UNKNOWN",
        )
        logger.info(f"Steg embed stub called: {steg_result}")

        # ── Step 12: Trigger alerts ────────────────────────────────────
        alert_triggered = False
        if risk_level in (RiskLevel.AMBER, RiskLevel.RED):
            await self.alert_service.trigger_alert(
                traveler_id=data.traveler_id,
                health_record_id=str(health_record.id),
                risk_level=risk_level,
                triggered_at_checkpoint=data.checkpoint_number,
                triggered_at_airport=data.airport_code,
                alert_type="SWAB_POSITIVE" if swab_is_positive else f"RISK_{risk_level.value}",
                message=ml_result.get("clinical_summary", {}).get("headline", "Risk alert triggered."),
            )
            alert_triggered = True

        # ── Step 13: Auto-create case if RED ──────────────────────────
        if risk_level == RiskLevel.RED:
            await self.case_service.create_case(
                traveler_id=data.traveler_id,
                risk_level=risk_level,
                health_record_id=str(health_record.id),
            )

        # ── Step 14: Audit log ─────────────────────────────────────────
        await self._audit(
            actor_id=agent_id,
            action="CHECKPOINT_SUBMITTED",
            resource_id=str(health_record.id),
            metadata={
                "checkpoint": data.checkpoint_number,
                "airport": data.airport_code,
                "risk_level": risk_level.value,
                "risk_score": risk_score,
                "traveler_id": data.traveler_id,
            },
        )

        logger.info(
            f"Checkpoint complete: traveler={data.traveler_id} | "
            f"cp={data.checkpoint_number} | risk={risk_level.value} | score={risk_score}"
        )

        return CheckpointResponse(
            success=True,
            health_record_id=str(health_record.id),
            risk_score=risk_score,
            risk_level=risk_level.value,
            status=checkpoint_status.value,
            clinical_headline=ml_result.get("clinical_summary", {}).get("headline"),
            clinical_summary=ml_result.get("clinical_summary", {}).get("summary"),
            top_factors=ml_result.get("top_factors"),
            alert_triggered=alert_triggered,
            message=f"Checkpoint {data.checkpoint_number} processed. Status: {checkpoint_status.value}",
        )

    # ─── Journey history ───────────────────────────────────────────────

    async def get_journey(self, traveler_id: str) -> Dict:
        """Fetch full health journey for a traveler across all checkpoints."""
        result = await self.db.execute(
            select(User).where(User.id == traveler_id)
        )
        traveler = result.scalar_one_or_none()
        if not traveler:
            raise NotFoundException("Traveler")

        records_result = await self.db.execute(
            select(HealthRecord)
            .where(HealthRecord.traveler_id == traveler_id)
            .order_by(HealthRecord.checkpoint_number.asc())
        )
        records = records_result.scalars().all()

        checkpoints = []
        for r in records:
            checkpoints.append({
                "checkpoint_number": r.checkpoint_number,
                "airport_code": r.airport_code,
                "temperature": r.temperature,
                "heart_rate": r.heart_rate,
                "respiration_rate": r.respiration_rate,
                "symptoms": r.symptoms,
                "swab_result": r.swab_result.value if r.swab_result else None,
                "icd10_codes": r.icd10_codes,
                "risk_score": r.risk_score,
                "risk_level": r.risk_level.value if r.risk_level else None,
                "status": r.status.value if r.status else None,
                "clinical_headline": r.clinical_headline,
                "screened_at": r.screened_at.isoformat() if r.screened_at else None,
            })

        current_risk = records[-1].risk_level.value if records else "UNKNOWN"

        return {
            "traveler_id": traveler_id,
            "traveler_name": traveler.full_name,
            "pnr": traveler.pnr,
            "checkpoints_completed": len(records),
            "current_risk_level": current_risk,
            "checkpoints": checkpoints,
        }

    # ─── Internal helpers ──────────────────────────────────────────────

    async def _build_journey_object(
        self,
        traveler_id: str,
        current_data: CheckpointSubmitRequest,
        icd10_codes: List[str],
    ) -> Dict:
        """
        Build the journey dict in the format expected by intern's ML functions.
        Fetches historical records and appends the current checkpoint data.
        """
        # Fetch previous checkpoint records
        result = await self.db.execute(
            select(HealthRecord)
            .where(HealthRecord.traveler_id == traveler_id)
            .order_by(HealthRecord.checkpoint_number.asc())
        )
        prev_records = result.scalars().all()

        checkpoints = []

        # Add historical records
        for r in prev_records:
            traveler_result = await self.db.execute(
                select(User).where(User.id == traveler_id)
            )
            traveler = traveler_result.scalar_one_or_none()

            checkpoints.append({
                "traveler_id": traveler_id,
                "pnr": traveler.pnr if traveler else "UNKNOWN",
                "checkpoint_no": r.checkpoint_number,
                "airport_code": r.airport_code,
                "temperature": r.temperature,
                "heart_rate": r.heart_rate,
                "respiration_rate": r.respiration_rate or 0,
                "weight": r.weight or 0,
                "age": traveler.age if traveler else 0,
                "origin_risk": 1,   # Default — could be fetched from Checkpoint table
                "swab_result": r.swab_result.value if r.swab_result else "PENDING",
                "symptoms": r.symptoms or {},
                "icd10_codes": r.icd10_codes or [],
                "timestamp": int(r.screened_at.timestamp()) if r.screened_at else 0,
            })

        # Append current checkpoint
        checkpoints.append({
            "traveler_id": traveler_id,
            "pnr": "CURRENT",
            "checkpoint_no": current_data.checkpoint_number,
            "airport_code": current_data.airport_code,
            "temperature": current_data.temperature,
            "heart_rate": current_data.heart_rate,
            "respiration_rate": current_data.respiration_rate or 0,
            "weight": current_data.weight or 0,
            "age": 0,
            "origin_risk": 1,
            "swab_result": current_data.swab_result,
            "symptoms": current_data.symptoms.model_dump(),
            "icd10_codes": icd10_codes,
            "timestamp": int(datetime.now(timezone.utc).timestamp()),
        })

        return {"traveler_id": traveler_id, "checkpoints": checkpoints}

    async def _audit(self, actor_id: str, action: str, resource_id: str, metadata: dict):
        log = AuditLog(
            actor_id=actor_id, actor_role="AGENT",
            action=action, resource_type="HealthRecord",
            resource_id=resource_id, metadata=metadata,
            row_hash=compute_row_hash({"actor": actor_id, "action": action, "resource": resource_id}),
        )
        self.db.add(log)
```

---

## SECTION 7 — WEARABLE SIMULATION

### Step 7.1 — Create `app/services/wearable_service.py`

```python
# app/services/wearable_service.py
"""
Wearable Simulation Service.
Generates realistic simulated health data that mimics real wearable device output.
Designed so that replacing simulated data with real API calls requires only
changing this service — all downstream logic stays identical.

Simulation modes:
- HEALTHY: stable vitals, normal ranges
- FEVER_DEVELOPING: progressive temperature and heart rate increase over time
- CRITICAL: high fever, elevated HR, Ebola-like pattern
"""
import numpy as np
import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.db_models import WearableReading, User
from app.core.redis_client import RedisKeys, redis_set, redis_get
from loguru import logger


class WearableSimulator:

    SIMULATION_PROFILES = {
        "HEALTHY": {
            "temp_base": 36.7, "temp_std": 0.2,
            "hr_base": 72, "hr_std": 5,
            "rr_base": 14, "rr_std": 1,
            "spo2_base": 98.5, "spo2_std": 0.5,
        },
        "FEVER_DEVELOPING": {
            "temp_base": 38.2, "temp_std": 0.3,
            "hr_base": 95, "hr_std": 8,
            "rr_base": 18, "rr_std": 2,
            "spo2_base": 97.0, "spo2_std": 0.8,
        },
        "CRITICAL": {
            "temp_base": 39.5, "temp_std": 0.4,
            "hr_base": 115, "hr_std": 10,
            "rr_base": 22, "rr_std": 3,
            "spo2_base": 95.0, "spo2_std": 1.5,
        },
        "EBOLA_SCENARIO_B": {
            # Progressively worsening — used in demo Scenario B
            "temp_base": 37.1, "temp_progression": 0.4,   # Rises 0.4°C per hour
            "hr_base": 78, "hr_progression": 5,
            "rr_base": 15, "rr_std": 1,
            "spo2_base": 97.5, "spo2_std": 0.5,
        },
    }

    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_reading(
        self,
        traveler_id: str,
        profile: str = "HEALTHY",
        hours_since_cp1: float = 0.0,
    ) -> Dict:
        """
        Generate a single simulated wearable reading.
        For progressive profiles (EBOLA_SCENARIO_B), hours_since_cp1 drives worsening.
        """
        config = self.SIMULATION_PROFILES.get(profile, self.SIMULATION_PROFILES["HEALTHY"])
        rng = np.random.default_rng()

        if profile == "EBOLA_SCENARIO_B":
            # Progressive deterioration
            temp = config["temp_base"] + (config["temp_progression"] * hours_since_cp1)
            temp += rng.normal(0, 0.15)
            hr = int(config["hr_base"] + (config["hr_progression"] * hours_since_cp1)
                     + rng.normal(0, 3))
        else:
            temp = round(rng.normal(config["temp_base"], config["temp_std"]), 1)
            hr = int(rng.normal(config["hr_base"], config["hr_std"]))

        rr = max(8, int(rng.normal(config.get("rr_base", 15), config.get("rr_std", 1))))
        spo2 = round(min(100.0, rng.normal(config.get("spo2_base", 98), config.get("spo2_std", 0.5))), 1)

        reading = {
            "traveler_id": traveler_id,
            "device_id": f"SIM-{traveler_id[:8].upper()}",
            "device_type": "SIMULATED_WEARABLE",
            "heart_rate": max(40, min(200, hr)),
            "respiration_rate": rr,
            "skin_temperature": max(35.0, min(42.0, temp)),
            "spo2": max(85.0, min(100.0, spo2)),
            "steps": int(rng.uniform(0, 50)),
            "activity_level": "RESTING",
            "is_simulated": True,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }

        logger.debug(f"Simulated reading [{profile}]: temp={reading['skin_temperature']} hr={reading['heart_rate']}")
        return reading

    def generate_bulk_readings(
        self,
        traveler_id: str,
        profile: str = "HEALTHY",
        count: int = 10,
        interval_minutes: int = 5,
    ) -> List[Dict]:
        """Generate a series of simulated readings over time."""
        readings = []
        for i in range(count):
            hours = (i * interval_minutes) / 60
            reading = self.generate_reading(traveler_id, profile, hours)
            readings.append(reading)
        return readings

    async def save_reading(self, reading: Dict) -> WearableReading:
        """Persist a wearable reading to the database."""
        record = WearableReading(
            traveler_id=reading["traveler_id"],
            device_id=reading["device_id"],
            device_type=reading["device_type"],
            heart_rate=reading["heart_rate"],
            respiration_rate=reading["respiration_rate"],
            skin_temperature=reading["skin_temperature"],
            spo2=reading["spo2"],
            steps=reading.get("steps"),
            activity_level=reading.get("activity_level"),
            is_simulated=True,
        )
        self.db.add(record)
        await self.db.flush()
        return record

    async def get_live_reading(self, traveler_id: str, profile: str = "HEALTHY") -> Dict:
        """
        Get a live reading from Redis cache.
        If not cached, generate a new reading and cache it.
        """
        key = RedisKeys.wearable_live(f"{traveler_id}-{profile}")
        cached = await redis_get(key)
        if cached:
            return cached

        reading = self.generate_reading(traveler_id, profile)
        await redis_set(key, reading, RedisKeys.WEARABLE_LIVE_TTL)
        return reading
```

---

### Step 7.2 — Create `app/routers/wearable.py`

```python
# app/routers/wearable.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.wearable_service import WearableSimulator
from app.dependencies import get_current_user, require_traveler
from app.models.db_models import User
from typing import Optional

router = APIRouter(prefix="/wearable", tags=["Wearable Device"])


@router.get("/live/{traveler_id}")
async def get_live_reading(
    traveler_id: str,
    profile: Optional[str] = Query("HEALTHY", description="Simulation profile: HEALTHY, FEVER_DEVELOPING, CRITICAL, EBOLA_SCENARIO_B"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get latest live simulated wearable reading for a traveler."""
    sim = WearableSimulator(db)
    return await sim.get_live_reading(traveler_id, profile)


@router.post("/sync/{traveler_id}")
async def sync_wearable_data(
    traveler_id: str,
    profile: Optional[str] = Query("HEALTHY"),
    count: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Sync bulk simulated wearable readings for a traveler (e.g. on flight landing)."""
    sim = WearableSimulator(db)
    readings = sim.generate_bulk_readings(traveler_id, profile, count)
    saved = []
    for reading in readings:
        record = await sim.save_reading(reading)
        saved.append(str(record.id))
    return {"readings_synced": len(saved), "reading_ids": saved}


@router.get("/history/{traveler_id}")
async def get_wearable_history(
    traveler_id: str,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get historical wearable readings for a traveler (for trend display in app)."""
    from sqlalchemy import select
    from app.models.db_models import WearableReading
    result = await db.execute(
        select(WearableReading)
        .where(WearableReading.traveler_id == traveler_id)
        .order_by(WearableReading.recorded_at.desc())
        .limit(limit)
    )
    records = result.scalars().all()
    return {
        "traveler_id": traveler_id,
        "total": len(records),
        "readings": [
            {
                "heart_rate": r.heart_rate,
                "respiration_rate": r.respiration_rate,
                "skin_temperature": r.skin_temperature,
                "spo2": r.spo2,
                "recorded_at": r.recorded_at.isoformat() if r.recorded_at else None,
            }
            for r in records
        ],
    }
```

---

## SECTION 8 — ALERT SYSTEM

### Step 8.1 — Create `app/services/alert_service.py`

```python
# app/services/alert_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.db_models import Alert, User, AlertLevel, RiskLevel, AuditLog
from app.services.notification_service import NotificationService
from app.core.redis_client import RedisKeys, redis_set
from app.core.security import compute_row_hash
from loguru import logger
from datetime import datetime, timezone
from typing import Optional


NEXT_CHECKPOINT_MAP = {
    1: (2, None),       # CP1 → notify CP2 (airport unknown at trigger time)
    2: (3, "BLR"),      # CP2 → notify CP3 (Bangalore as default destination)
    3: (None, None),    # CP3 is final
}

ALERT_LEVEL_MAP = {
    RiskLevel.AMBER: AlertLevel.HIGH,
    RiskLevel.RED: AlertLevel.CRITICAL,
}


class AlertService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.notif = NotificationService()

    async def trigger_alert(
        self,
        traveler_id: str,
        health_record_id: str,
        risk_level: RiskLevel,
        triggered_at_checkpoint: int,
        triggered_at_airport: str,
        alert_type: str,
        message: str,
    ) -> Alert:
        """
        Create an alert record and:
        1. Store pending alert in Redis for the next checkpoint's agent dashboard
        2. Send FCM push notification to the next airport's agents
        3. If RED: escalate to health authority
        """
        next_cp, next_airport = NEXT_CHECKPOINT_MAP.get(triggered_at_checkpoint, (None, None))
        alert_level = ALERT_LEVEL_MAP.get(risk_level, AlertLevel.HIGH)

        alert = Alert(
            traveler_id=traveler_id,
            health_record_id=health_record_id,
            alert_level=alert_level,
            alert_type=alert_type,
            message=message,
            triggered_at_checkpoint=triggered_at_checkpoint,
            triggered_at_airport=triggered_at_airport,
            notify_checkpoint=next_cp,
            notify_airport=next_airport,
        )
        self.db.add(alert)
        await self.db.flush()

        # Store pending alert in Redis so next checkpoint's agent sees it immediately
        alert_data = {
            "alert_id": str(alert.id),
            "traveler_id": traveler_id,
            "alert_level": alert_level.value,
            "alert_type": alert_type,
            "message": message,
            "from_airport": triggered_at_airport,
            "from_checkpoint": triggered_at_checkpoint,
        }
        await redis_set(
            RedisKeys.alert_pending(traveler_id),
            alert_data,
            RedisKeys.ALERT_PENDING_TTL,
        )

        # Send FCM push notification (async, non-blocking)
        try:
            await self.notif.send_alert_notification(
                topic=f"agents_{next_airport}" if next_airport else "agents_all",
                title=f"⚠️ {alert_level.value} ALERT — Incoming traveler",
                body=message,
                data=alert_data,
            )
            alert.fcm_sent = True
        except Exception as e:
            logger.error(f"FCM notification failed for alert {alert.id}: {e}")
            alert.fcm_sent = False

        # Auto-escalate RED alerts
        if risk_level == RiskLevel.RED:
            await self._escalate_to_authority(alert, traveler_id)

        await self._audit(
            action="ALERT_TRIGGERED",
            resource_id=str(alert.id),
            metadata={"alert_level": alert_level.value, "type": alert_type,
                      "traveler": traveler_id, "airport": triggered_at_airport},
        )

        logger.warning(
            f"ALERT TRIGGERED: {alert_level.value} | traveler={traveler_id} | "
            f"type={alert_type} | cp={triggered_at_checkpoint} | airport={triggered_at_airport}"
        )
        return alert

    async def _escalate_to_authority(self, alert: Alert, traveler_id: str):
        """Escalate RED cases to Indian health authority (ICMR stub for prototype)."""
        # PROTOTYPE: Log the escalation. Production: call ICMR/health ministry API.
        logger.critical(
            f"ESCALATION TO HEALTH AUTHORITY: traveler={traveler_id} | alert={alert.id} | "
            f"level={alert.alert_level.value}"
        )
        alert.is_escalated = True
        alert.escalated_to = "ICMR_HEALTH_AUTHORITY"
        alert.escalated_to = "ICMR_STUB"  # Prototype stub

    async def _audit(self, action: str, resource_id: str, metadata: dict):
        log = AuditLog(
            action=action, resource_type="Alert", resource_id=resource_id,
            metadata=metadata,
            row_hash=compute_row_hash({"action": action, "resource": resource_id}),
        )
        self.db.add(log)
```

---

### Step 8.2 — Create `app/services/notification_service.py`

```python
# app/services/notification_service.py
import firebase_admin
from firebase_admin import credentials, messaging
from app.config import settings
from loguru import logger
from typing import Optional
import os


class NotificationService:
    _initialized = False

    def __init__(self):
        if not NotificationService._initialized:
            self._init_firebase()

    def _init_firebase(self):
        try:
            if os.path.exists(settings.firebase_credentials_path):
                cred = credentials.Certificate(settings.firebase_credentials_path)
                firebase_admin.initialize_app(cred)
                NotificationService._initialized = True
                logger.info("Firebase Admin SDK initialized.")
            else:
                logger.warning(
                    f"Firebase credentials not found at {settings.firebase_credentials_path}. "
                    "Push notifications will be logged only (prototype mode)."
                )
                NotificationService._initialized = True  # Mark initialized to prevent retry loop
        except Exception as e:
            logger.error(f"Firebase initialization failed: {e}")

    async def send_to_device(self, fcm_token: str, title: str, body: str, data: dict = None) -> Optional[str]:
        """Send push notification to a specific device."""
        try:
            message = messaging.Message(
                notification=messaging.Notification(title=title, body=body),
                data={str(k): str(v) for k, v in (data or {}).items()},
                token=fcm_token,
            )
            response = messaging.send(message)
            logger.info(f"FCM sent to device: {response}")
            return response
        except Exception as e:
            logger.warning(f"FCM send to device failed (prototype — logging only): {e}")
            logger.info(f"PROTOTYPE NOTIFICATION → device={fcm_token[:20]}... | title={title} | body={body}")
            return None

    async def send_alert_notification(self, topic: str, title: str, body: str, data: dict = None) -> Optional[str]:
        """Send push notification to a topic (e.g., all agents at an airport)."""
        try:
            message = messaging.Message(
                notification=messaging.Notification(title=title, body=body),
                data={str(k): str(v) for k, v in (data or {}).items()},
                topic=topic,
            )
            response = messaging.send(message)
            logger.info(f"FCM topic notification sent: topic={topic} | id={response}")
            return response
        except Exception as e:
            logger.warning(f"FCM topic send failed (prototype — logging only): {e}")
            logger.info(f"PROTOTYPE NOTIFICATION → topic={topic} | title={title} | body={body}")
            return None
```

---

## SECTION 9 — CASE MANAGEMENT

### Step 9.1 — Create `app/services/case_service.py`

```python
# app/services/case_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.db_models import Case, User, AuditLog, RiskLevel, CaseStatus
from app.core.exceptions import NotFoundException
from app.core.security import compute_row_hash
from loguru import logger
from datetime import datetime, timezone


class CaseService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_case(
        self,
        traveler_id: str,
        risk_level: RiskLevel,
        health_record_id: str,
    ) -> Case:
        """
        Auto-create a case file when a traveler hits RED risk level.
        Generates sequential case number: AHS-YYYY-NNNNN
        """
        # Generate case number
        year = datetime.now(timezone.utc).year
        count_result = await self.db.execute(
            select(func.count(Case.id)).where(
                Case.case_number.like(f"AHS-{year}-%")
            )
        )
        count = count_result.scalar() or 0
        case_number = f"AHS-{year}-{str(count + 1).zfill(5)}"

        case = Case(
            case_number=case_number,
            traveler_id=traveler_id,
            status=CaseStatus.OPEN,
            risk_level=risk_level,
        )
        self.db.add(case)
        await self.db.flush()

        await self._audit("CASE_CREATED", str(case.id),
                          {"case_number": case_number, "risk_level": risk_level.value})

        logger.warning(f"Case created: {case_number} | traveler={traveler_id} | risk={risk_level.value}")
        return case

    async def update_case_status(self, case_id: str, status: CaseStatus,
                                  notes: str = None, agent_id: str = None) -> Case:
        result = await self.db.execute(select(Case).where(Case.id == case_id))
        case = result.scalar_one_or_none()
        if not case:
            raise NotFoundException("Case")

        case.status = status
        if notes:
            case.notes = notes
        if status in (CaseStatus.RESOLVED,):
            case.closed_at = datetime.now(timezone.utc)

        await self._audit("CASE_UPDATED", case_id,
                          {"new_status": status.value, "updated_by": agent_id})
        return case

    async def _audit(self, action: str, resource_id: str, metadata: dict):
        log = AuditLog(
            action=action, resource_type="Case", resource_id=resource_id,
            metadata=metadata,
            row_hash=compute_row_hash({"action": action, "resource": resource_id}),
        )
        self.db.add(log)
```

---

## SECTION 10 — ADMIN DASHBOARD API

### Step 10.1 — Create `app/services/admin_service.py`

```python
# app/services/admin_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.db_models import (
    User, HealthRecord, Alert, Case, AuditLog,
    RiskLevel, CaseStatus, UserRole
)
from datetime import datetime, timezone, timedelta
from typing import Dict, Any


class AdminService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_stats(self) -> Dict[str, Any]:
        """
        Returns aggregated system statistics for the admin dashboard.
        All queries are async and run concurrently where possible.
        """
        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        # Total travelers
        total_travelers = await self.db.scalar(
            select(func.count(User.id)).where(User.role == UserRole.TRAVELER)
        )

        # Today's screenings
        today_screenings = await self.db.scalar(
            select(func.count(HealthRecord.id))
            .where(HealthRecord.screened_at >= today)
        )

        # Risk level breakdown today
        risk_counts = {}
        for level in RiskLevel:
            count = await self.db.scalar(
                select(func.count(HealthRecord.id))
                .where(and_(
                    HealthRecord.screened_at >= today,
                    HealthRecord.risk_level == level,
                ))
            )
            risk_counts[level.value] = count or 0

        # Active cases
        open_cases = await self.db.scalar(
            select(func.count(Case.id))
            .where(Case.status.in_([CaseStatus.OPEN, CaseStatus.INVESTIGATING]))
        )

        # Unresolved alerts
        unresolved_alerts = await self.db.scalar(
            select(func.count(Alert.id)).where(Alert.is_resolved == False)
        )

        # 7-day screening trend
        trend = []
        for i in range(7):
            day_start = today - timedelta(days=i)
            day_end = day_start + timedelta(days=1)
            day_count = await self.db.scalar(
                select(func.count(HealthRecord.id))
                .where(and_(
                    HealthRecord.screened_at >= day_start,
                    HealthRecord.screened_at < day_end,
                ))
            )
            trend.append({
                "date": day_start.strftime("%Y-%m-%d"),
                "screenings": day_count or 0,
            })

        return {
            "total_travelers_registered": total_travelers or 0,
            "today_screenings": today_screenings or 0,
            "risk_breakdown_today": risk_counts,
            "open_cases": open_cases or 0,
            "unresolved_alerts": unresolved_alerts or 0,
            "screening_trend_7d": list(reversed(trend)),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    async def list_cases(self, status: str = None, limit: int = 50) -> list:
        query = select(Case).order_by(Case.created_at.desc()).limit(limit)
        if status:
            query = query.where(Case.status == CaseStatus(status))
        result = await self.db.execute(query)
        cases = result.scalars().all()
        return [
            {
                "id": str(c.id),
                "case_number": c.case_number,
                "traveler_id": str(c.traveler_id),
                "status": c.status.value,
                "risk_level": c.risk_level.value,
                "created_at": c.created_at.isoformat(),
                "closed_at": c.closed_at.isoformat() if c.closed_at else None,
            }
            for c in cases
        ]
```

---

## SECTION 11 — STEG STUB

### Step 11.1 — Create `app/steg/steg_stub.py`

```python
# app/steg/steg_stub.py
"""
STEGANOGRAPHY STUB — PLACEHOLDER ONLY.

The real steganography implementation is handled separately by the lead developer
and is NOT part of this codebase. This stub file defines the interface contract
that the checkpoint service expects.

When the real steg module is integrated:
1. Replace this file with the real implementation.
2. The function signatures must remain identical.
3. Do NOT change how this module is called from checkpoint_service.py.
"""
from loguru import logger
from typing import Optional, Dict


class StegStub:
    """
    Stub implementation of the Steganography module.
    All methods log what they would do and return placeholder responses.
    """

    async def trigger_embed(
        self,
        traveler_id: str,
        health_record_id: str,
        icd10_payload: str,
        pnr: str,
    ) -> Dict:
        """
        [STUB] Trigger embedding of ICD-10 payload into traveler's photo.
        Real implementation: POST to internal /steg/embed endpoint with internal token.
        """
        logger.info(
            f"[STEG STUB] embed triggered: traveler={traveler_id} | "
            f"record={health_record_id} | payload_len={len(icd10_payload)}"
        )
        return {
            "stub": True,
            "message": "Steg embed stub called. Real implementation to be integrated.",
            "traveler_id": traveler_id,
            "health_record_id": health_record_id,
            "payload_length": len(icd10_payload),
        }

    async def trigger_extract(
        self,
        traveler_id: str,
        photo_path: str,
        pnr: str,
    ) -> Dict:
        """
        [STUB] Trigger extraction of ICD-10 payload from traveler's photo.
        Real implementation: POST to internal /steg/extract endpoint with internal token.
        """
        logger.info(
            f"[STEG STUB] extract triggered: traveler={traveler_id} | photo={photo_path}"
        )
        return {
            "stub": True,
            "message": "Steg extract stub called. Real implementation to be integrated.",
            "traveler_id": traveler_id,
            "photo_path": photo_path,
            "extracted_payload": None,
        }
```

---

## SECTION 12 — ML BRIDGE

### Step 12.1 — Create `app/ml/ml_bridge.py`

```python
# app/ml/ml_bridge.py
"""
ML Bridge — Wires intern's ML functions into the AeroHealth backend.

When the intern delivers their ml/ module:
1. Copy their ml/ folder into the backend directory.
2. Uncomment the real imports below.
3. Remove the fallback implementations.
4. All function signatures are locked — the intern must match them exactly.
"""
from loguru import logger
from typing import Dict, Optional
import random


# ─── Real imports (uncomment when intern delivers their module) ────────
# from ml.health_intelligence import (
#     predict_risk,
#     analyse_trends,
#     detect_anomaly,
#     generate_clinical_summary,
# )

# ─── Fallback implementations (used until intern delivers) ────────────

def _fallback_predict_risk(journey: dict) -> dict:
    """Fallback risk prediction using simple rule-based logic."""
    checkpoints = journey.get("checkpoints", [])
    if not checkpoints:
        return {"risk_score": 0, "risk_level": "UNKNOWN", "alert_needed": False,
                "top_factors": [], "override_red": False}

    latest = checkpoints[-1]
    temp = latest.get("temperature", 36.5)
    hr = latest.get("heart_rate", 72)
    swab = latest.get("swab_result", "NEG")
    symptoms = latest.get("symptoms", {})

    if swab == "POS":
        return {"risk_score": 100, "risk_level": "RED", "alert_needed": True,
                "top_factors": [{"feature": "swab_positive", "impact": "CRITICAL"}],
                "override_red": True}

    score = 0
    if temp >= 39.0: score += 40
    elif temp >= 38.5: score += 30
    elif temp >= 37.5: score += 15

    if hr > 110: score += 25
    elif hr > 95: score += 15

    if symptoms.get("bleeding"): score += 30
    if symptoms.get("vomiting"): score += 10
    if symptoms.get("myalgia"): score += 5

    # Trend: check if temp rising
    if len(checkpoints) > 1:
        prev_temp = checkpoints[-2].get("temperature", temp)
        if temp - prev_temp > 1.0: score += 20

    score = min(100, score)
    risk_level = "RED" if score >= 70 else ("AMBER" if score >= 40 else "GREEN")

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "alert_needed": risk_level != "GREEN",
        "top_factors": [{"feature": "temperature", "value": temp, "impact": "HIGH"}],
        "override_red": False,
        "checkpoint_assessed": latest.get("checkpoint_no", 1),
    }


def _fallback_analyse_trends(journey: dict) -> dict:
    """Fallback trend analysis using simple delta calculations."""
    checkpoints = journey.get("checkpoints", [])
    if len(checkpoints) < 2:
        return {"overall_trajectory": "STABLE", "data_points": len(checkpoints),
                "temperature_trend": "STABLE", "hr_trend": "STABLE",
                "critical_flags": [], "new_symptoms": []}

    first, last = checkpoints[0], checkpoints[-1]
    temp_delta = last.get("temperature", 0) - first.get("temperature", 0)
    hr_delta = last.get("heart_rate", 0) - first.get("heart_rate", 0)

    flags = []
    if temp_delta > 1.0: flags.append("TEMP_RISE_OVER_1C")
    if temp_delta > 2.0: flags.append("TEMP_RISE_OVER_2C")
    if last.get("symptoms", {}).get("bleeding"): flags.append("BLEEDING_ONSET")

    trajectory = "DETERIORATING" if temp_delta > 0.5 or hr_delta > 15 else "STABLE"

    return {
        "temperature_trend": "RISING" if temp_delta > 0.3 else ("FALLING" if temp_delta < -0.3 else "STABLE"),
        "temp_velocity": round(temp_delta / max(len(checkpoints) - 1, 1), 2),
        "hr_trend": "RISING" if hr_delta > 5 else "STABLE",
        "critical_flags": flags,
        "overall_trajectory": trajectory,
        "data_points": len(checkpoints),
        "new_symptoms": [],
        "symptom_trend": "STABLE",
    }


def _fallback_detect_anomaly(record: dict, journey: dict = None) -> dict:
    """Fallback anomaly detection using simple rule checks."""
    temp = record.get("temperature", 36.5)
    hr = record.get("heart_rate", 72)
    symptoms = record.get("symptoms", {})

    anomaly_types = []
    if hr > 110 and temp < 37.5:
        anomaly_types.append("HR_TEMP_MISMATCH")
    if all(not v for v in symptoms.values()) and temp > 38.5:
        anomaly_types.append("SYMPTOM_VITAL_MISMATCH")

    return {
        "is_anomaly": len(anomaly_types) > 0,
        "anomaly_score": 0.6 if anomaly_types else 0.1,
        "anomaly_types": anomaly_types,
        "confidence": "MEDIUM" if anomaly_types else "LOW",
        "description": f"Anomaly detected: {', '.join(anomaly_types)}" if anomaly_types else "No anomaly.",
    }


def _fallback_clinical_summary(journey: dict, risk_assessment: dict, trend_report: dict) -> dict:
    """Fallback template-based clinical summary (no LLM)."""
    risk = risk_assessment.get("risk_level", "UNKNOWN")
    score = risk_assessment.get("risk_score", 0)
    checkpoints = journey.get("checkpoints", [])
    latest = checkpoints[-1] if checkpoints else {}
    temp = latest.get("temperature", 0)
    hr = latest.get("heart_rate", 0)

    headlines = {
        "RED": f"HIGH RISK — Immediate intervention required (Score: {score}/100)",
        "AMBER": f"ELEVATED RISK — Enhanced monitoring required (Score: {score}/100)",
        "GREEN": f"LOW RISK — Traveler appears healthy (Score: {score}/100)",
        "UNKNOWN": "Risk assessment pending.",
    }
    summaries = {
        "RED": f"This traveler has a risk score of {score}/100. Temperature: {temp}°C, Heart rate: {hr}bpm. Recommend immediate isolation and Ebola PCR testing.",
        "AMBER": f"This traveler has elevated readings. Temperature: {temp}°C, Heart rate: {hr}bpm. Enhanced monitoring recommended at next checkpoint.",
        "GREEN": f"Vitals within normal range. Temperature: {temp}°C, Heart rate: {hr}bpm. Cleared to proceed.",
        "UNKNOWN": "Insufficient data for assessment.",
    }
    actions = {
        "RED": "ISOLATE immediately. Arrange Ebola PCR test. Notify health authority.",
        "AMBER": "Flag for secondary screening at next checkpoint. Monitor wearable data.",
        "GREEN": "Clear to proceed. Standard entry procedures.",
        "UNKNOWN": "Perform manual health assessment.",
    }

    return {
        "headline": headlines.get(risk, headlines["UNKNOWN"]),
        "summary": summaries.get(risk, summaries["UNKNOWN"]),
        "recommended_action": actions.get(risk, actions["UNKNOWN"]),
        "risk_level": risk,
        "model_used": "FALLBACK_RULE_BASED",
        "tokens_used": 0,
    }


# ─── ML Bridge class ──────────────────────────────────────────────────

class MLBridge:
    """
    Bridge between the backend and the intern's ML module.
    Uses fallback implementations until the real module is delivered.
    Toggle ML_MODULE_ENABLED in .env to switch.
    """

    async def full_assessment(self, journey: dict) -> dict:
        """
        Run full ML assessment: risk scoring + trend analysis + anomaly detection + clinical summary.
        Returns a combined result dict that the checkpoint service uses.
        """
        try:
            # Try real ML module first
            risk = self._predict_risk(journey)
            trends = self._analyse_trends(journey)
            latest_record = journey.get("checkpoints", [{}])[-1]
            anomaly = self._detect_anomaly(latest_record, journey)
            clinical = self._generate_summary(journey, risk, trends)

            return {
                "risk_score": risk.get("risk_score"),
                "risk_level": risk.get("risk_level"),
                "probability": risk.get("probability"),
                "alert_needed": risk.get("alert_needed"),
                "top_factors": risk.get("top_factors"),
                "override_red": risk.get("override_red", False),
                "trends": trends,
                "anomaly": anomaly,
                "clinical_summary": clinical,
            }

        except Exception as e:
            logger.error(f"ML assessment failed: {e}. Using fallback.")
            risk = _fallback_predict_risk(journey)
            trends = _fallback_analyse_trends(journey)
            latest = journey.get("checkpoints", [{}])[-1]
            anomaly = _fallback_detect_anomaly(latest, journey)
            clinical = _fallback_clinical_summary(journey, risk, trends)
            return {
                "risk_score": risk.get("risk_score"),
                "risk_level": risk.get("risk_level"),
                "alert_needed": risk.get("alert_needed"),
                "top_factors": risk.get("top_factors"),
                "override_red": risk.get("override_red", False),
                "trends": trends,
                "anomaly": anomaly,
                "clinical_summary": clinical,
            }

    def _predict_risk(self, journey: dict) -> dict:
        # Uncomment when intern delivers: return predict_risk(journey)
        return _fallback_predict_risk(journey)

    def _analyse_trends(self, journey: dict) -> dict:
        # Uncomment when intern delivers: return analyse_trends(journey)
        return _fallback_analyse_trends(journey)

    def _detect_anomaly(self, record: dict, journey: dict = None) -> dict:
        # Uncomment when intern delivers: return detect_anomaly(record, journey)
        return _fallback_detect_anomaly(record, journey)

    def _generate_summary(self, journey: dict, risk: dict, trends: dict) -> dict:
        # Uncomment when intern delivers: return generate_clinical_summary(journey, risk, trends)
        return _fallback_clinical_summary(journey, risk, trends)
```

---

## SECTION 13 — MAIN APP & ROUTERS

### Step 13.1 — Create `app/routers/checkpoint.py`

```python
# app/routers/checkpoint.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.checkpoint_service import CheckpointService
from app.schemas.checkpoint_schemas import CheckpointSubmitRequest, CheckpointResponse
from app.dependencies import require_agent, get_current_user
from app.models.db_models import User

router = APIRouter(prefix="/checkpoint", tags=["Checkpoint"])


@router.post("/submit", response_model=CheckpointResponse)
async def submit_checkpoint(
    data: CheckpointSubmitRequest,
    db: AsyncSession = Depends(get_db),
    agent: User = Depends(require_agent),
):
    """
    Submit health screening data for a traveler at the current checkpoint.
    Runs full ML assessment, saves record, triggers alerts if needed.
    Only AGENT role can call this endpoint.
    """
    service = CheckpointService(db)
    return await service.submit_checkpoint(data, agent_id=str(agent.id))


@router.get("/journey/{traveler_id}")
async def get_journey(
    traveler_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the full health journey for a traveler across all checkpoints."""
    service = CheckpointService(db)
    return await service.get_journey(traveler_id)


@router.get("/history/{pnr}")
async def get_history_by_pnr(
    pnr: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fetch traveler health history by PNR (flight booking reference)."""
    from sqlalchemy import select
    from app.models.db_models import User as UserModel
    result = await db.execute(select(UserModel).where(UserModel.pnr == pnr))
    traveler = result.scalar_one_or_none()
    if not traveler:
        from app.core.exceptions import NotFoundException
        raise NotFoundException(f"No traveler found with PNR {pnr}")
    service = CheckpointService(db)
    return await service.get_journey(str(traveler.id))
```

---

### Step 13.2 — Create `app/routers/admin.py`

```python
# app/routers/admin.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.admin_service import AdminService
from app.services.case_service import CaseService
from app.dependencies import get_current_user
from app.models.db_models import User, CaseStatus
from typing import Optional

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.get("/dashboard")
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get aggregated dashboard statistics."""
    service = AdminService(db)
    return await service.get_dashboard_stats()


@router.get("/cases")
async def list_cases(
    status: Optional[str] = Query(None, description="Filter by status: OPEN, INVESTIGATING, RESOLVED, ESCALATED"),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all cases with optional status filter."""
    service = AdminService(db)
    return await service.list_cases(status=status, limit=limit)


@router.put("/case/{case_id}/status")
async def update_case_status(
    case_id: str,
    status: str,
    notes: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update the status of a case."""
    service = CaseService(db)
    case = await service.update_case_status(
        case_id=case_id,
        status=CaseStatus(status),
        notes=notes,
        agent_id=str(current_user.id),
    )
    return {"message": "Case updated.", "case_id": case_id, "new_status": case.status.value}
```

---

### Step 13.3 — Create `app/main.py`

```python
# app/main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from loguru import logger
import time

from app.config import settings
from app.core.database import init_db, close_db
from app.core.redis_client import init_redis, close_redis
from app.core.logging_config import setup_logging
from app.core.exceptions import AeroHealthException

from app.routers import (
    auth, checkpoint, icd10, wearable,
    alerts, cases, admin
)

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Setup logging
setup_logging()

# Rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("=" * 60)
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info("=" * 60)

    await init_db()
    await init_redis()

    logger.info("AeroHealth Sentinel backend is ready.")
    yield

    logger.info("Shutting down...")
    await close_db()
    await close_redis()
    logger.info("Shutdown complete.")


# ── FastAPI app ────────────────────────────────────────────────────────

app = FastAPI(
    title="AeroHealth Sentinel API",
    description="Advanced Transit Health Monitoring Platform — Ebola & Hemorrhagic Fever Detection",
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request logging middleware ─────────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 2)
    logger.info(
        f"{request.method} {request.url.path} | "
        f"status={response.status_code} | {duration}ms | "
        f"ip={request.client.host if request.client else 'unknown'}"
    )
    return response


# ── Global exception handler ───────────────────────────────────────────

@app.exception_handler(AeroHealthException)
async def aerohealth_exception_handler(request: Request, exc: AeroHealthException):
    logger.error(f"AeroHealthException: {exc.message} | path={request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "status_code": exc.status_code},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc} | path={request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error.", "detail": str(exc) if settings.debug else "Contact support."},
    )


# ── Routers ────────────────────────────────────────────────────────────

app.include_router(auth.router, prefix="/api/v1")
app.include_router(checkpoint.router, prefix="/api/v1")
app.include_router(icd10.router, prefix="/api/v1")
app.include_router(wearable.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")

# Lazy imports for optional routers
try:
    from app.routers import alerts as alerts_router, cases as cases_router
    app.include_router(alerts_router.router, prefix="/api/v1")
    app.include_router(cases_router.router, prefix="/api/v1")
except ImportError:
    logger.warning("Optional routers (alerts, cases) not found — skipping.")


# ── Health check ───────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }


@app.get("/", tags=["System"])
async def root():
    return {
        "message": "AeroHealth Sentinel API",
        "version": settings.app_version,
        "docs": "/docs",
    }
```

---

## SECTION 14 — DOCKER COMPOSE

### Step 14.1 — Create `docker-compose.yml`

```yaml
# docker-compose.yml
version: "3.9"

services:

  # ── PostgreSQL ─────────────────────────────────────────────────────
  postgres:
    image: postgres:15-alpine
    container_name: aerohealth_postgres
    environment:
      POSTGRES_DB: aerohealth_db
      POSTGRES_USER: aerohealth
      POSTGRES_PASSWORD: aerohealth_pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U aerohealth -d aerohealth_db"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  # ── Redis ──────────────────────────────────────────────────────────
  redis:
    image: redis:7-alpine
    container_name: aerohealth_redis
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  # ── FastAPI Backend ─────────────────────────────────────────────────
  backend:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: aerohealth_backend
    env_file:
      - .env
    environment:
      DATABASE_URL: postgresql+asyncpg://aerohealth:aerohealth_pass@postgres:5432/aerohealth_db
      DATABASE_SYNC_URL: postgresql://aerohealth:aerohealth_pass@postgres:5432/aerohealth_db
      REDIS_URL: redis://redis:6379/0
      CELERY_BROKER_URL: redis://redis:6379/1
      CELERY_RESULT_BACKEND: redis://redis:6379/2
    volumes:
      - .:/app
      - ./logs:/app/logs
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  # ── Celery Worker ──────────────────────────────────────────────────
  celery_worker:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: aerohealth_celery
    env_file:
      - .env
    environment:
      DATABASE_URL: postgresql+asyncpg://aerohealth:aerohealth_pass@postgres:5432/aerohealth_db
      REDIS_URL: redis://redis:6379/0
      CELERY_BROKER_URL: redis://redis:6379/1
    volumes:
      - .:/app
    depends_on:
      - postgres
      - redis
    restart: unless-stopped
    command: celery -A app.core.celery_app worker --loglevel=info

volumes:
  postgres_data:
  redis_data:
```

---

### Step 14.2 — Create `Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p logs

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## SECTION 15 — TEST SUITE

### Step 15.1 — Create `tests/conftest.py`

```python
# tests/conftest.py
import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.main import app
from app.core.database import Base, get_db
from app.config import settings

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine_test = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(bind=engine_test, class_=AsyncSession,
                                          expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session():
    async with TestingSessionLocal() as session:
        yield session


@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
```

---

### Step 15.2 — Create `tests/test_auth.py`

```python
# tests/test_auth.py
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_traveler(client: AsyncClient):
    response = await client.post("/api/v1/auth/register", json={
        "phone": "+919876543210",
        "full_name": "Test Traveler",
        "role": "TRAVELER",
        "passport_number": "A1234567",
        "pnr": "AI302",
        "age": 34,
    })
    assert response.status_code == 201
    assert "user_id" in response.json()


@pytest.mark.asyncio
async def test_register_agent(client: AsyncClient):
    response = await client.post("/api/v1/auth/register", json={
        "phone": "+919876543211",
        "full_name": "Test Agent",
        "role": "AGENT",
        "airport_code": "BLR",
        "agent_badge_id": "AGT-001",
    })
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_register_duplicate_phone(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "phone": "+919876543212",
        "full_name": "Duplicate User",
        "role": "TRAVELER",
    })
    response = await client.post("/api/v1/auth/register", json={
        "phone": "+919876543212",
        "full_name": "Duplicate User 2",
        "role": "TRAVELER",
    })
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_invalid_phone_format(client: AsyncClient):
    response = await client.post("/api/v1/auth/register", json={
        "phone": "9876543210",        # Missing +country code
        "full_name": "Bad Phone",
        "role": "TRAVELER",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_invalid_role(client: AsyncClient):
    response = await client.post("/api/v1/auth/register", json={
        "phone": "+919876543213",
        "full_name": "Bad Role",
        "role": "SUPERADMIN",           # Invalid role
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

---

### Step 15.3 — Create `tests/test_icd10.py`

```python
# tests/test_icd10.py
import pytest
from app.services.icd10_service import ICD10Service


@pytest.mark.asyncio
async def test_compress_expand_roundtrip(db_session):
    """Compress then expand — should get same data back."""
    service = ICD10Service(db_session)
    payload = service.compress(
        traveler_id="TRV-001",
        pnr="AI302",
        airport_code="NBO",
        checkpoint_number=1,
        temperature=38.7,
        heart_rate=102,
        respiration_rate=18,
        weight=68.0,
        swab_result="NEG",
        icd10_codes=["A98.4", "R50.9", "R53.83"],
        status="WATCH",
        agent_id="AGT-001",
        latitude=1.286,
        longitude=36.817,
    )
    assert isinstance(payload, str)
    assert len(payload) > 50
    assert "PNR:AI302" in payload
    assert "AIRPORT:NBO" in payload

    expanded = service.expand(payload)
    assert expanded["pnr"] == "AI302"
    assert expanded["airport_code"] == "NBO"
    assert expanded["vitals"]["temperature"] == 38.7
    assert expanded["vitals"]["heart_rate"] == 102
    assert "A98.4" in expanded["icd10_codes"]
    assert expanded["signature_valid"] is True


@pytest.mark.asyncio
async def test_tampered_payload_rejected(db_session):
    """Tampered payload should raise ValueError."""
    service = ICD10Service(db_session)
    payload = service.compress(
        traveler_id="TRV-002", pnr="AI303", airport_code="DXB",
        checkpoint_number=2, temperature=37.0, heart_rate=75,
        respiration_rate=14, weight=70.0, swab_result="NEG",
        icd10_codes=["R50.9"], status="CLEAR", agent_id=None,
    )
    # Tamper with payload
    tampered = payload.replace("T:37.0", "T:40.0")
    with pytest.raises(ValueError, match="signature"):
        service.expand(tampered)


@pytest.mark.asyncio
async def test_symptoms_to_icd10_ebola(db_session):
    """High fever with bleeding should produce Ebola and hemorrhage codes."""
    service = ICD10Service(db_session)
    codes = service.symptoms_to_icd10(
        symptoms={"fever": True, "bleeding": True, "fatigue": True, "myalgia": False, "vomiting": False, "rash": False},
        temperature=39.2,
    )
    assert "A98.4" in codes   # Suspected Ebola (high temp)
    assert "R58" in codes     # Hemorrhage
    assert "R53.83" in codes  # Fatigue


@pytest.mark.asyncio
async def test_severity_total(db_session):
    """Severity total for Ebola codes should be high."""
    service = ICD10Service(db_session)
    total = service.get_severity_total(["A98.4", "R58", "R50.9"])
    assert total == 22   # 10 + 8 + 4
```

---

### Step 15.4 — Create `tests/test_checkpoint.py`

```python
# tests/test_checkpoint.py
import pytest
from app.services.checkpoint_service import CheckpointService
from app.schemas.checkpoint_schemas import CheckpointSubmitRequest, SymptomsInput
from app.services.auth_service import AuthService
from app.schemas.auth_schemas import RegisterRequest


async def _create_traveler_and_agent(db):
    """Helper: create a traveler and agent for checkpoint tests."""
    auth = AuthService(db)

    traveler_data = RegisterRequest(
        phone="+919000000001",
        full_name="Amara Diallo",
        role="TRAVELER",
        passport_number="KE123456",
        pnr="ET401",
        age=34,
        nationality="Kenyan",
    )
    traveler = await auth.register_user(traveler_data)

    agent_data = RegisterRequest(
        phone="+919000000002",
        full_name="Checkpoint Agent",
        role="AGENT",
        airport_code="NBO",
        agent_badge_id="AGT-BLR-001",
    )
    agent = await auth.register_user(agent_data)
    return traveler, agent


@pytest.mark.asyncio
async def test_checkpoint_1_green(db_session):
    """Healthy traveler at CP1 should get GREEN status."""
    traveler, agent = await _create_traveler_and_agent(db_session)

    service = CheckpointService(db_session)
    result = await service.submit_checkpoint(
        data=CheckpointSubmitRequest(
            traveler_id=str(traveler.id),
            checkpoint_number=1,
            airport_code="NBO",
            temperature=36.8,
            heart_rate=72,
            respiration_rate=14,
            weight=70.0,
            symptoms=SymptomsInput(),
            swab_result="NEG",
        ),
        agent_id=str(agent.id),
    )
    assert result.success is True
    assert result.risk_level == "GREEN"
    assert result.alert_triggered is False


@pytest.mark.asyncio
async def test_swab_positive_forces_red(db_session):
    """Positive swab must ALWAYS produce RED regardless of ML score."""
    traveler_data = RegisterRequest(
        phone="+919000000003",
        full_name="Swab Positive Patient",
        role="TRAVELER",
        pnr="KQ100",
        age=45,
    )
    auth = AuthService(db_session)
    traveler = await auth.register_user(traveler_data)

    agent_data = RegisterRequest(
        phone="+919000000004",
        full_name="Dubai Agent",
        role="AGENT",
        airport_code="DXB",
    )
    agent = await auth.register_user(agent_data)

    service = CheckpointService(db_session)
    result = await service.submit_checkpoint(
        data=CheckpointSubmitRequest(
            traveler_id=str(traveler.id),
            checkpoint_number=2,
            airport_code="DXB",
            temperature=38.1,           # Only moderate fever
            heart_rate=88,
            symptoms=SymptomsInput(fever=True),
            swab_result="POS",          # POSITIVE SWAB
        ),
        agent_id=str(agent.id),
    )
    assert result.risk_level == "RED"       # Must be RED
    assert result.alert_triggered is True   # Must trigger alert
```

---

## SECTION 16 — RUN & VERIFY

### Step 16.1 — Run the Full Application

```bash
# 1. Start infrastructure
docker-compose up postgres redis -d

# 2. Wait for healthy status
docker-compose ps

# 3. Activate venv
source venv/bin/activate

# 4. Run migrations
alembic upgrade head

# 5. Start FastAPI server
uvicorn app.main:app --reload --port 8000

# 6. Verify API is live
curl http://localhost:8000/health
# Expected: {"status":"healthy","app":"AeroHealth Sentinel","version":"1.0.0"}

# 7. Open Swagger docs
# Browse to: http://localhost:8000/docs
```

### Step 16.2 — Run Tests

```bash
# Install test dependencies (already in requirements.txt)
pip install aiosqlite pytest-asyncio

# Run all tests
pytest tests/ -v --tb=short

# Expected: All tests pass
# Minimum: test_auth.py (5 tests) + test_icd10.py (4 tests) + test_checkpoint.py (2 tests) = 11 tests
```

### Step 16.3 — Run Docker (Full Stack)

```bash
# Build and start everything
docker-compose up --build

# Verify all services healthy
docker-compose ps

# Test via Docker
curl http://localhost:8000/health
```

---

## SECTION 17 — SEED DATA FOR DEMO

After the backend is running, run this Python script to seed the 4 demo scenarios:

```python
# seed_demo.py — Run after server is up: python seed_demo.py
import httpx
import asyncio

BASE_URL = "http://localhost:8000/api/v1"

DEMO_TRAVELERS = [
    {
        "phone": "+254700000001",
        "full_name": "James Omondi",          # SCENARIO A — Clean
        "role": "TRAVELER",
        "passport_number": "KE001001",
        "pnr": "ET401A",
        "age": 36,
        "nationality": "Kenyan",
    },
    {
        "phone": "+263772000002",
        "full_name": "Tendai Moyo",           # SCENARIO B — Fever developing
        "role": "TRAVELER",
        "passport_number": "ZW002002",
        "pnr": "ET401B",
        "age": 28,
        "nationality": "Zimbabwean",
    },
    {
        "phone": "+254700000003",
        "full_name": "Akinyi Ochieng",        # SCENARIO C — Positive swab
        "role": "TRAVELER",
        "passport_number": "KE003003",
        "pnr": "ET401C",
        "age": 45,
        "nationality": "Kenyan",
    },
    {
        "phone": "+243970000004",
        "full_name": "Celestin Kabila",       # SCENARIO D — Anomalous pattern
        "role": "TRAVELER",
        "passport_number": "CD004004",
        "pnr": "ET401D",
        "age": 52,
        "nationality": "Congolese",
    },
]

DEMO_AGENTS = [
    {"phone": "+254700000010", "full_name": "Agent Nairobi", "role": "AGENT", "airport_code": "NBO"},
    {"phone": "+971500000011", "full_name": "Agent Dubai", "role": "AGENT", "airport_code": "DXB"},
    {"phone": "+918000000012", "full_name": "Agent Bangalore", "role": "AGENT", "airport_code": "BLR"},
]


async def seed():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        print("Seeding demo travelers and agents...")
        for user in DEMO_TRAVELERS + DEMO_AGENTS:
            r = await client.post("/auth/register", json=user)
            print(f"  {user['full_name']}: {r.status_code} — {r.json().get('user_id', r.json().get('detail', ''))}")
        print("Done. Use the user IDs to run demo checkpoint scenarios.")


asyncio.run(seed())
```

---

## CHECKLIST — AGENT COMPLETION VERIFICATION

Before marking the backend as complete, verify every item:

- [ ] Virtual environment created and all packages installed
- [ ] `python -c "import fastapi, sqlalchemy, redis, stegano; print('OK')"` passes
- [ ] `.env` file created with all required variables
- [ ] All 17 directories and `__init__.py` files created
- [ ] All 9 database models in `db_models.py` — no missing fields
- [ ] `alembic upgrade head` runs without errors
- [ ] `app/core/redis_client.py` — all key patterns and helpers implemented
- [ ] `app/core/security.py` — OTP, JWT, HMAC, audit hash all implemented
- [ ] `app/services/auth_service.py` — register, send_otp, verify_otp, refresh all implemented
- [ ] `app/services/icd10_service.py` — compress, expand, symptoms_to_icd10, severity all implemented
- [ ] `app/services/checkpoint_service.py` — full 14-step flow implemented
- [ ] `app/services/wearable_service.py` — all simulation profiles working
- [ ] `app/services/alert_service.py` — alert creation, Redis storage, FCM, escalation
- [ ] `app/services/notification_service.py` — Firebase with graceful fallback
- [ ] `app/services/case_service.py` — case creation with sequential numbering
- [ ] `app/services/admin_service.py` — dashboard stats and case listing
- [ ] `app/steg/steg_stub.py` — stub with correct interface (never implement steg here)
- [ ] `app/ml/ml_bridge.py` — fallbacks working, real ML import commented and ready
- [ ] All routers registered in `app/main.py`
- [ ] `docker-compose.yml` — postgres, redis, backend, celery all defined
- [ ] `Dockerfile` created
- [ ] `curl http://localhost:8000/health` returns `{"status":"healthy"}`
- [ ] `http://localhost:8000/docs` shows Swagger UI with all endpoints
- [ ] `pytest tests/ -v` — all 11+ tests pass
- [ ] `seed_demo.py` runs and creates 4 demo travelers + 3 demo agents

---

> **AGENT NOTE:** When the intern delivers their `ml/` folder, open `app/ml/ml_bridge.py`,
> uncomment the 4 real imports at the top, and remove or comment out the fallback implementations.
> No other file needs to change. The integration is designed to be a 4-line swap.

> **STEG NOTE:** When the steganography module is ready, replace `app/steg/steg_stub.py`
> with the real implementation. The `trigger_embed` and `trigger_extract` function signatures
> must remain identical. No other file needs to change.
MDEOF
echo "Done."