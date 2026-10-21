"""
Pydantic schemas for ICD-10 compression endpoints
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional


class CompressRequest(BaseModel):
    """Request to compress clinical data"""
    pnr: str = Field(..., max_length=20)
    traveler_id: int
    checkpoint_code: str = Field(..., max_length=10)
    icd10_codes: List[str] = Field(default_factory=list)
    vitals: Dict[str, float] = Field(..., description="temperature, heart_rate, spo2")
    swab_result: Optional[str] = None
    checkpoint_status: str = Field(..., description="GREEN, AMBER, or RED")


class CompressResponse(BaseModel):
    """Compressed payload response"""
    payload: str = Field(..., description="Signed pipe-delimited payload")
    size_bytes: int
    message: str = "Payload compressed successfully"


class ExpandRequest(BaseModel):
    """Request to expand payload"""
    payload: str


class ExpandResponse(BaseModel):
    """Expanded payload response"""
    version: str
    pnr: str
    traveler_id: int
    checkpoint_code: str
    icd10_codes: List[str]
    vitals: Dict[str, Optional[float]]
    swab_result: str
    checkpoint_status: str
    signature_valid: bool


class SymptomsToICD10Request(BaseModel):
    """Convert symptoms to ICD-10 codes"""
    symptoms: Dict[str, bool] = Field(
        ...,
        description="Symptom checklist: fever, nausea, vomiting, etc.",
        example={
            "fever": True,
            "headache": True,
            "vomiting": False
        }
    )


class SymptomsToICD10Response(BaseModel):
    """ICD-10 codes from symptoms"""
    icd10_codes: List[str]
    severity_score: float
    count: int
