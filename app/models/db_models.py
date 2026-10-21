"""
SQLAlchemy Database Models
All 9 tables for AeroHealth Sentinel
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
import enum


# ============== ENUMS ==============

class UserRole(str, enum.Enum):
    """User roles in the system"""
    TRAVELER = "TRAVELER"
    AGENT = "AGENT"
    ADMIN = "ADMIN"


class CheckpointStatus(str, enum.Enum):
    """Health status at checkpoint"""
    GREEN = "GREEN"  # Cleared
    AMBER = "AMBER"  # Watch/Monitor
    RED = "RED"      # Quarantine


class CaseStatus(str, enum.Enum):
    """Case management status"""
    OPEN = "OPEN"
    UNDER_INVESTIGATION = "UNDER_INVESTIGATION"
    RESOLVED = "RESOLVED"
    ESCALATED_TO_ICMR = "ESCALATED_TO_ICMR"


class StegJobStatus(str, enum.Enum):
    """Steganography job status"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# ============== MODELS ==============

class User(Base):
    """
    User table - handles both TRAVELER and AGENT roles
    Uses phone number as primary authentication
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(15), unique=True, nullable=False, index=True)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.TRAVELER)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True)
    passport_number = Column(String(20), nullable=True)  # For travelers
    nationality = Column(String(100), nullable=True)
    checkpoint_id = Column(Integer, ForeignKey("checkpoints.id"), nullable=True)  # For agents
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    checkpoint = relationship("Checkpoint", back_populates="agents")
    health_records = relationship("HealthRecord", back_populates="traveler", foreign_keys="HealthRecord.traveler_id")
    steg_blobs = relationship("SteganographyBlob", back_populates="traveler")
    alerts = relationship("Alert", back_populates="traveler", foreign_keys="Alert.traveler_id")
    cases = relationship("Case", back_populates="traveler", foreign_keys="Case.traveler_id")
    medical_documents = relationship("MedicalDocument", back_populates="traveler", foreign_keys="MedicalDocument.traveler_id")
    questionnaire_chats = relationship("QuestionnaireChat", back_populates="traveler", foreign_keys="QuestionnaireChat.traveler_id")

    __table_args__ = (
        Index("idx_user_phone", "phone"),
        Index("idx_user_role", "role"),
    )


class Checkpoint(Base):
    """
    Checkpoint table - airport screening locations
    Tracks GPS coordinates and metadata
    """
    __tablename__ = "checkpoints"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False)  # e.g., "CP1", "CP2", "CP3"
    name = Column(String(255), nullable=False)  # e.g., "Jomo Kenyatta International (Nairobi)"
    country = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timezone = Column(String(50), default="UTC")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    agents = relationship("User", back_populates="checkpoint")
    health_records = relationship("HealthRecord", back_populates="checkpoint")

    __table_args__ = (
        Index("idx_checkpoint_code", "code"),
    )


class HealthRecord(Base):
    """
    HealthRecord table - append-only health screening data
    One record per checkpoint visit
    """
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    checkpoint_id = Column(Integer, ForeignKey("checkpoints.id"), nullable=False)
    pnr = Column(String(20), nullable=False, index=True)  # Passenger Name Record

    # Vitals
    temperature = Column(Float, nullable=False)
    weight = Column(Float, nullable=True)
    blood_pressure_systolic = Column(Integer, nullable=True)
    blood_pressure_diastolic = Column(Integer, nullable=True)
    heart_rate = Column(Integer, nullable=True)
    oxygen_saturation = Column(Float, nullable=True)

    # Symptoms (JSONB for flexibility)
    symptoms = Column(JSONB, nullable=True)  # {"fever": true, "cough": false, ...}

    # ICD-10 Compressed Payload
    icd10_payload = Column(Text, nullable=False)  # Pipe-delimited compressed data

    # Lab Results
    swab_test_result = Column(String(20), nullable=True)  # "POSITIVE", "NEGATIVE", "PENDING"

    # Risk Assessment
    ml_risk_score = Column(Float, nullable=True)  # 0.0 to 1.0
    checkpoint_status = Column(SQLEnum(CheckpointStatus), nullable=False)

    # Metadata
    screened_by_agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    traveler = relationship("User", back_populates="health_records", foreign_keys=[traveler_id])
    checkpoint = relationship("Checkpoint", back_populates="health_records")
    risk_breakdown = relationship("RiskBreakdown", back_populates="health_record", uselist=False)

    __table_args__ = (
        Index("idx_health_record_traveler", "traveler_id"),
        Index("idx_health_record_pnr", "pnr"),
        Index("idx_health_record_status", "checkpoint_status"),
    )


class SteganographyBlob(Base):
    """
    SteganographyBlob table - tracks encrypted photos with hidden payloads
    NEVER stores encryption keys - only metadata
    """
    __tablename__ = "steganography_blobs"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    health_record_id = Column(Integer, ForeignKey("health_records.id"), nullable=False)

    # Photo metadata
    photo_url = Column(String(512), nullable=False)  # S3/filesystem path
    photo_hash = Column(String(64), nullable=False)  # SHA-256 for integrity

    # Payload metadata (NOT the key!)
    payload_version = Column(String(10), default="1.0")
    embedded_at = Column(DateTime, default=datetime.utcnow)

    # Extraction tracking
    extracted_count = Column(Integer, default=0)
    last_extracted_at = Column(DateTime, nullable=True)

    # Relationships
    traveler = relationship("User", back_populates="steg_blobs")

    __table_args__ = (
        Index("idx_steg_blob_traveler", "traveler_id"),
        Index("idx_steg_blob_health_record", "health_record_id"),
    )


class Alert(Base):
    """
    Alert table - risk alert audit trail
    Triggered when checkpoint status is AMBER or RED
    """
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    health_record_id = Column(Integer, ForeignKey("health_records.id"), nullable=False)

    alert_type = Column(String(50), nullable=False)  # "AMBER_ALERT", "RED_ALERT"
    severity = Column(Integer, nullable=False)  # 1-5 (5 = critical)
    message = Column(Text, nullable=False)

    # Notification tracking
    notified_checkpoint_ids = Column(JSONB, nullable=True)  # [2, 3] - next checkpoints
    notification_sent_at = Column(DateTime, nullable=True)
    notification_status = Column(String(20), default="PENDING")  # PENDING, SENT, FAILED

    # Resolution
    acknowledged_by_agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    traveler = relationship("User", back_populates="alerts", foreign_keys=[traveler_id])

    __table_args__ = (
        Index("idx_alert_traveler", "traveler_id"),
        Index("idx_alert_type", "alert_type"),
    )


class ICD10Mapping(Base):
    """
    ICD10Mapping table - medical code reference
    Maps symptoms to ICD-10 codes with severity weights
    """
    __tablename__ = "icd10_mappings"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True)  # e.g., "A98.4"
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)  # "EBOLA", "FEVER", etc.
    severity_weight = Column(Float, default=1.0)  # 0.0 to 10.0
    is_reportable = Column(Boolean, default=False)  # Requires government notification
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_icd10_code", "code"),
        Index("idx_icd10_category", "category"),
    )


class WearableReading(Base):
    """
    WearableReading table - wearable device data (Fitbit/Apple/Garmin/WHOOP)
    Stores time-series vitals for trend analysis
    Supports both real OAuth and synthetic data
    """
    __tablename__ = "wearable_readings"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Provider info (for real OAuth integration)
    provider = Column(String(50), nullable=True)  # "FITBIT", "APPLE_HEALTH", "GARMIN", "WHOOP", "SYNTHETIC"
    provider_user_id = Column(String(100), nullable=True)  # External user ID from provider
    access_token = Column(String(500), nullable=True)  # OAuth access token (encrypted in production)
    refresh_token = Column(String(500), nullable=True)  # OAuth refresh token
    token_expires_at = Column(DateTime, nullable=True)  # Token expiry time

    # Vitals snapshot
    heart_rate = Column(Integer, nullable=False)
    temperature = Column(Float, nullable=False)
    spo2 = Column(Float, nullable=False)
    steps = Column(Integer, default=0)

    # Metadata
    device_id = Column(String(50), nullable=True)
    reading_timestamp = Column(DateTime, default=datetime.utcnow)
    synced_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_wearable_traveler", "traveler_id"),
        Index("idx_wearable_timestamp", "reading_timestamp"),
        Index("idx_wearable_provider", "provider"),
    )


class AuditLog(Base):
    """
    AuditLog table - immutable audit trail with SHA-256 hash chain
    Blockchain-inspired append-only log
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)  # "USER_REGISTERED", "CHECKPOINT_SUBMIT", etc.
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Who did it
    target_entity = Column(String(50), nullable=True)  # "User", "HealthRecord", etc.
    target_id = Column(Integer, nullable=True)

    # Event details
    details = Column(JSONB, nullable=True)  # Full event context
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(512), nullable=True)

    # Hash chain (blockchain simulation)
    previous_hash = Column(String(64), nullable=True)  # SHA-256 of previous log entry
    current_hash = Column(String(64), nullable=False, unique=True)  # SHA-256 of this entry

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_audit_action", "action"),
        Index("idx_audit_actor", "actor_id"),
        Index("idx_audit_created", "created_at"),
    )


class Case(Base):
    """
    Case table - RED/AMBER case management
    Tracks escalation and resolution
    """
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, nullable=False, index=True)  # AHS-2026-00001
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    health_record_id = Column(Integer, ForeignKey("health_records.id"), nullable=False)

    # Case details
    status = Column(SQLEnum(CaseStatus), nullable=False, default=CaseStatus.OPEN)
    severity = Column(Integer, nullable=False)  # 1-5
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Assignment
    assigned_to_agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_at = Column(DateTime, nullable=True)

    # Resolution
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    traveler = relationship("User", back_populates="cases", foreign_keys=[traveler_id])

    __table_args__ = (
        Index("idx_case_number", "case_number"),
        Index("idx_case_traveler", "traveler_id"),
        Index("idx_case_status", "status"),
    )


class StegJob(Base):
    """
    Steganography job queue (Redis-backed processing)
    Tracks embedding/extraction jobs with status
    """
    __tablename__ = "steg_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(50), unique=True, nullable=False, index=True)  # UUID
    job_type = Column(String(20), nullable=False)  # "EMBED" or "EXTRACT"
    status = Column(SQLEnum(StegJobStatus), default=StegJobStatus.PENDING, nullable=False)

    # Job input data
    traveler_id = Column(Integer, nullable=True)
    health_record_id = Column(Integer, nullable=True)
    payload = Column(Text, nullable=True)  # Data to embed
    image_url = Column(String(500), nullable=True)  # Input image path

    # Job output
    output_image_url = Column(String(500), nullable=True)  # Stego image path
    extracted_data = Column(Text, nullable=True)  # Extracted payload
    integrity_verified = Column(Boolean, default=False)

    # Processing metadata
    priority = Column(Integer, default=5)  # 1-10, higher = more urgent
    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    error_message = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index("idx_steg_job_status", "status"),
        Index("idx_steg_job_created", "created_at"),
        Index("idx_steg_job_priority", "priority"),
    )


class StegConfig(Base):
    """
    Steganography system configuration
    Runtime settings for steg workers
    """
    __tablename__ = "steg_config"

    id = Column(Integer, primary_key=True, index=True)
    config_key = Column(String(100), unique=True, nullable=False, index=True)
    config_value = Column(Text, nullable=False)
    description = Column(Text, nullable=True)

    # Metadata
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
