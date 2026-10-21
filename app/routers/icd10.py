"""
ICD-10 Compression API Routes
Compress, expand, and map symptoms to codes
"""
from fastapi import APIRouter, Depends
from app.schemas.icd10_schemas import (
    CompressRequest,
    CompressResponse,
    ExpandRequest,
    ExpandResponse,
    SymptomsToICD10Request,
    SymptomsToICD10Response
)
from app.services.icd10_service import ICD10Service
from app.dependencies import require_agent_or_admin


router = APIRouter(prefix="/icd10", tags=["ICD-10 Engine"])


@router.post("/compress", response_model=CompressResponse)
async def compress_payload(
    request: CompressRequest,
    _: bool = Depends(require_agent_or_admin)
):
    """
    Compress clinical data into signed payload

    **Requires**: AGENT or ADMIN role

    Returns pipe-delimited payload with HMAC signature.
    """
    payload = ICD10Service.compress(
        pnr=request.pnr,
        traveler_id=request.traveler_id,
        checkpoint_code=request.checkpoint_code,
        icd10_codes=request.icd10_codes,
        vitals=request.vitals,
        swab_result=request.swab_result,
        checkpoint_status=request.checkpoint_status
    )

    return CompressResponse(
        payload=payload,
        size_bytes=len(payload.encode("utf-8"))
    )


@router.post("/expand", response_model=ExpandResponse)
async def expand_payload(
    request: ExpandRequest,
    _: bool = Depends(require_agent_or_admin)
):
    """
    Expand and verify signed payload

    **Requires**: AGENT or ADMIN role

    Verifies HMAC signature and returns structured data.
    """
    expanded = ICD10Service.expand(request.payload)
    return ExpandResponse(**expanded)


@router.post("/symptoms-to-codes", response_model=SymptomsToICD10Response)
async def symptoms_to_codes(
    request: SymptomsToICD10Request,
    _: bool = Depends(require_agent_or_admin)
):
    """
    Convert symptom checklist to ICD-10 codes

    **Requires**: AGENT or ADMIN role

    Maps symptoms (fever, vomiting, etc.) to medical codes.
    """
    icd10_codes = ICD10Service.symptoms_to_icd10(request.symptoms)
    severity_score = ICD10Service.calculate_severity_score(icd10_codes)

    return SymptomsToICD10Response(
        icd10_codes=icd10_codes,
        severity_score=severity_score,
        count=len(icd10_codes)
    )
