"""
Medical Document API Router
Endpoints for PDF upload, extraction, and auto-fill
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid
import os
import logging

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.db_models import User, UserRole
from app.models.medical_document import MedicalDocument
from app.schemas.medical import (
    MedicalDocumentResponse,
    MedicalDocumentList,
    AutoFillDataResponse
)
from app.services.medical_service import MedicalService, UPLOAD_DIR

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/medical", tags=["Medical Extraction"])


@router.post("/upload", response_model=MedicalDocumentResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_medical_document(
    background_tasks: BackgroundTasks,
    traveler_id: int = Form(...),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload medical PDF for automated data extraction.

    **Workflow:**
    1. Agent uploads traveler's medical report (blood test, discharge summary, etc.)
    2. File saved to storage
    3. Database record created (status: pending)
    4. Background task started for extraction
    5. Returns immediately with file_id (agent can poll for results)

    **Permissions:** AGENT only
    """
    # Authorization: Only agents can upload
    if current_user.role != UserRole.AGENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only agents can upload medical documents"
        )

    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are accepted"
        )

    # Validate file size (max 10MB)
    content = await file.read()
    file_size = len(content)

    if file_size > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 10MB limit"
        )

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file uploaded"
        )

    # Generate unique file ID
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{file.filename}")

    # Save file to disk
    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        logger.error(f"Failed to save uploaded file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save file"
        )

    # Create database record
    doc = MedicalDocument(
        traveler_id=traveler_id,
        file_id=file_id,
        original_filename=file.filename,
        file_path=file_path,
        file_size_bytes=file_size,
        uploaded_by=current_user.id,
        extraction_status="pending"
    )

    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    logger.info(f"Medical document uploaded: {file_id} by agent {current_user.id} for traveler {traveler_id}")

    # Start background extraction task
    service = MedicalService(db)
    background_tasks.add_task(service.process_document, doc.id)

    return doc


@router.get("/{file_id}", response_model=MedicalDocumentResponse)
async def get_medical_document(
    file_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get medical document extraction results.

    **Use cases:**
    - Agent polls to check extraction status
    - Agent views extracted data before form auto-fill
    - Traveler views their medical documents

    **Status values:**
    - `pending`: Just uploaded, not processed yet
    - `processing`: LLM extraction in progress
    - `success`: Extraction complete, data available
    - `failed`: Extraction failed (see error_message)
    """
    result = await db.execute(
        select(MedicalDocument).where(MedicalDocument.file_id == file_id)
    )
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medical document not found"
        )

    # Authorization: Only traveler themselves or any agent can view
    if current_user.role == UserRole.TRAVELER and current_user.id != doc.traveler_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own medical documents"
        )

    return doc


@router.get("/traveler/{traveler_id}/documents", response_model=MedicalDocumentList)
async def list_traveler_documents(
    traveler_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all medical documents for a traveler.

    **Permissions:**
    - Traveler: Can only view their own documents
    - Agent: Can view any traveler's documents
    """
    # Authorization
    if current_user.role == UserRole.TRAVELER and current_user.id != traveler_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own documents"
        )

    result = await db.execute(
        select(MedicalDocument)
        .where(MedicalDocument.traveler_id == traveler_id)
        .order_by(MedicalDocument.uploaded_at.desc())
    )
    documents = result.scalars().all()

    return {
        "documents": documents,
        "total": len(documents)
    }


@router.get("/traveler/{traveler_id}/autofill", response_model=AutoFillDataResponse)
async def get_autofill_data(
    traveler_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get auto-fill data from latest medical extraction.

    **Use case:**
    - Agent opens HealthEntryForm for traveler
    - Mobile app calls this endpoint
    - If medical document exists and extracted successfully, form pre-fills with data
    - Agent verifies and submits

    **Response:**
    - `has_medical_document`: True if extraction available
    - `temperature`, `heart_rate`, etc.: Suggested form values
    - `symptoms`: Pre-checked symptom checkboxes
    - `notes_suggestion`: Text for agent notes field

    **Permissions:** AGENT only
    """
    # Authorization: Only agents can get autofill data
    if current_user.role != UserRole.AGENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only agents can access autofill data"
        )

    service = MedicalService(db)
    autofill_data = await service.get_autofill_data(traveler_id)

    return autofill_data
