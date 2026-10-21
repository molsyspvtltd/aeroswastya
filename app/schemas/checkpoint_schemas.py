"""
Pydantic schemas for checkpoint operations
"""
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from app.models.db_models import CheckpointStatus


class SymptomsInput(BaseModel):
    """Symptom checklist for ICD-10 generation"""
    fever: bool = False
    nausea: bool = False
    vomiting: bool = False
    diarrhea: bool = False
    muscle_pain: bool = False
    joint_pain: bool = False
    fatigue: bool = False
    headache: bool = False
    rash: bool = False
    bleeding: bool = False
    chills: bool = False
    bloody_stool: bool = False


class CheckpointSubmitRequest(BaseModel):
    """Health screening submission at checkpoint"""
    traveler_id: int
    checkpoint_id: int
    pnr: str = Field(..., max_length=20, description="Passenger Name Record")

    # Vitals
    temperature: float = Field(..., ge=30.0, le=45.0, description="Body temperature in Celsius")
    weight: Optional[float] = Field(None, ge=20.0, le=300.0)
    blood_pressure_systolic: Optional[int] = Field(None, ge=60, le=250)
    blood_pressure_diastolic: Optional[int] = Field(None, ge=40, le=150)
    heart_rate: Optional[int] = Field(None, ge=30, le=220)
    oxygen_saturation: Optional[float] = Field(None, ge=50.0, le=100.0)

    # Symptoms
    symptoms: SymptomsInput

    # Lab Results
    swab_test_result: Optional[str] = Field(None, description="POSITIVE, NEGATIVE, PENDING")

    # Agent notes
    notes: Optional[str] = None


class RiskAssessment(BaseModel):
    """ML risk assessment result"""
    risk_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: str  # LOW, MEDIUM, HIGH
    shap_explanations: Optional[List[Dict]] = None


class TrendAnalysis(BaseModel):
    """Trend analysis from ML"""
    trend: str  # STABLE, IMPROVING, DETERIORATING
    anomalies_detected: bool
    confidence: float


class CheckpointResponse(BaseModel):
    """Response after checkpoint submission"""
    health_record_id: int
    checkpoint_status: CheckpointStatus
    risk_assessment: RiskAssessment
    trend_analysis: TrendAnalysis
    clinical_summary: str
    icd10_payload: str
    alert_triggered: bool
    case_created: Optional[int] = None  # Case ID if RED
    message: str


class JourneyHistoryItem(BaseModel):
    """Single checkpoint in journey"""
    checkpoint_id: int
    checkpoint_name: str
    checkpoint_code: str
    screened_at: str
    temperature: float
    checkpoint_status: CheckpointStatus
    risk_score: Optional[float]
    icd10_codes: List[str]


class JourneyResponse(BaseModel):
    """Full journey history for a traveler"""
    traveler_id: int
    pnr: str
    checkpoints: List[JourneyHistoryItem]
    total_checkpoints: int
    current_status: CheckpointStatus
