"""
Medical Extraction Pydantic Schemas
Request/response models for medical document processing and questionnaires
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ========== MEDICAL EXTRACTION SCHEMAS ==========

class TravelExposure(BaseModel):
    """Travel and exposure history"""
    high_risk_transit_21_days: Optional[bool] = None
    contact_with_sick_individuals: Optional[bool] = None
    attended_healthcare_facility_abroad: Optional[bool] = None


class Vitals(BaseModel):
    """Real-time vital signs"""
    heart_rate_bpm: Optional[float] = None
    spo2_percentage: Optional[float] = None
    respiratory_rate_bpm: Optional[float] = None
    temperature_celsius: Optional[float] = None
    systolic_bp: Optional[float] = None
    diastolic_bp: Optional[float] = None


class Symptoms(BaseModel):
    """Active symptoms"""
    fever: Optional[bool] = None
    cough: Optional[bool] = None
    breathing_difficulty: Optional[bool] = None
    nausea: Optional[bool] = None
    vomiting: Optional[bool] = None
    diarrhea: Optional[bool] = None
    muscle_pain: Optional[bool] = None
    fatigue: Optional[bool] = None
    unexplained_bleeding_or_bruising: Optional[bool] = None


class LabMarkers(BaseModel):
    """Critical lab test results"""
    platelet_count: Optional[float] = None
    wbc_count: Optional[float] = None
    crp_inflammation: Optional[float] = None
    ast_alt_liver_enzymes: Optional[float] = None
    creatinine_kidney: Optional[float] = None


class Vulnerabilities(BaseModel):
    """Underlying health conditions"""
    diabetes_uncontrolled: Optional[bool] = None
    hypertension: Optional[bool] = None
    heart_disease: Optional[bool] = None
    immunosuppressed: Optional[bool] = None
    respiratory_disease: Optional[bool] = None


class MedicalExtractionResult(BaseModel):
    """Complete medical data extracted from PDF"""
    patient_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    travel_and_exposure: TravelExposure = Field(default_factory=TravelExposure)
    real_time_iot_vitals: Vitals = Field(default_factory=Vitals)
    active_symptoms: Symptoms = Field(default_factory=Symptoms)
    critical_lab_markers: LabMarkers = Field(default_factory=LabMarkers)
    underlying_vulnerabilities: Vulnerabilities = Field(default_factory=Vulnerabilities)


# ========== MEDICAL DOCUMENT SCHEMAS ==========

class MedicalDocumentCreate(BaseModel):
    """Request to upload medical document"""
    traveler_id: int


class MedicalDocumentResponse(BaseModel):
    """Medical document with extraction results"""
    id: int
    traveler_id: int
    file_id: str
    original_filename: str
    file_size_bytes: Optional[int] = None
    uploaded_at: datetime
    extraction_status: str
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    extracted_json: Optional[Dict[str, Any]] = None
    clinical_summary: Optional[str] = None
    airport_summary: Optional[str] = None
    preliminary_risk_score: Optional[int] = None
    preliminary_risk_level: Optional[str] = None

    class Config:
        from_attributes = True


class MedicalDocumentList(BaseModel):
    """List of medical documents for a traveler"""
    documents: List[MedicalDocumentResponse]
    total: int


# ========== RISK BREAKDOWN SCHEMAS ==========

class RiskFactor(BaseModel):
    """Individual risk factor with points"""
    factor: str
    points: int
    severity: str  # low/medium/high/critical


class RiskBreakdownResponse(BaseModel):
    """Dual risk assessment response"""
    id: int
    health_record_id: int

    # ML Model
    ml_risk_score: float
    ml_confidence: Optional[float] = None
    ml_risk_level: str
    ml_breakdown: Optional[Dict[str, Any]] = None

    # Rule Engine
    rule_risk_score: int
    rule_risk_level: str
    rule_color: str
    rule_breakdown: List[Dict[str, Any]]
    rule_recommendations: List[str]

    # Combined
    final_risk_score: float
    final_risk_level: str
    final_color: str

    # Agreement
    models_agree: bool
    confidence_level: str
    score_difference: float

    created_at: datetime

    class Config:
        from_attributes = True


# ========== QUESTIONNAIRE SCHEMAS ==========

class QuestionnaireStartResponse(BaseModel):
    """Start new questionnaire session"""
    chat_id: str
    message: str
    status: str


class QuestionnaireMessageRequest(BaseModel):
    """Send message in questionnaire"""
    chat_id: str
    message: str


class QuestionnaireMessageResponse(BaseModel):
    """AI response in questionnaire"""
    chat_id: str
    ai_response: str
    is_complete: bool
    extracted_data: Optional[Dict[str, Any]] = None
    current_risk_score: Optional[int] = None
    current_risk_level: Optional[str] = None


class QuestionnaireChatResponse(BaseModel):
    """Full questionnaire chat session"""
    id: int
    chat_id: str
    traveler_id: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    messages: List[Dict[str, Any]]
    extracted_data: Optional[Dict[str, Any]] = None
    current_risk_score: Optional[int] = None
    current_risk_level: Optional[str] = None
    total_messages: int
    completion_percentage: int

    class Config:
        from_attributes = True


# ========== AUTO-FILL SCHEMA ==========

class AutoFillDataResponse(BaseModel):
    """Auto-fill data for health entry form"""
    has_medical_document: bool
    extracted_data: Optional[MedicalExtractionResult] = None

    # Suggested values for form fields
    temperature: Optional[float] = None
    heart_rate: Optional[int] = None
    oxygen_saturation: Optional[float] = None
    blood_pressure_systolic: Optional[int] = None
    blood_pressure_diastolic: Optional[int] = None

    # Symptoms (pre-checked)
    symptoms: Dict[str, bool] = Field(default_factory=dict)

    # Lab results
    swab_test_result: Optional[str] = None

    # Notes for agent
    notes_suggestion: Optional[str] = None
