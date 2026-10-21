"""
Medical Document Extraction Service
Background processing of uploaded medical PDFs
"""
import os
import time
import logging
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.medical_document import MedicalDocument
from app.ml.pdf_processor import PDFProcessor
from app.ml.llm_client import extract_medical_json, generate_clinical_summary, generate_airport_summary
from app.ml.risk_engine import calculate_risk
from app.core.config import settings

logger = logging.getLogger(__name__)

UPLOAD_DIR = "uploads/medical_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class MedicalService:
    """Service for medical document processing"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def process_document(self, doc_id: int) -> None:
        """
        Background task: Extract medical data from uploaded PDF.

        Steps:
        1. Extract text from PDF
        2. Call LLM for structured extraction
        3. Calculate preliminary risk score
        4. Generate clinical + airport summaries
        5. Save all results to database

        Args:
            doc_id: MedicalDocument ID
        """
        start_time = time.time()

        # Get document from database
        result = await self.db.execute(
            select(MedicalDocument).where(MedicalDocument.id == doc_id)
        )
        doc = result.scalar_one_or_none()

        if not doc:
            logger.error(f"Medical document {doc_id} not found")
            return

        try:
            # Update status to processing
            doc.extraction_status = "processing"
            await self.db.commit()

            logger.info(f"[Medical Doc {doc_id}] Starting extraction for {doc.original_filename}")

            # Step 1: Extract text from PDF
            logger.info(f"[Medical Doc {doc_id}] Step 1: Extracting text from PDF")
            processor = PDFProcessor()
            chunks = processor.process_pdf(doc.file_path)

            if not chunks:
                raise ValueError("No text could be extracted from PDF")

            full_text = "\n\n".join(chunk.text for chunk in chunks)
            logger.info(f"[Medical Doc {doc_id}] Extracted {len(full_text)} characters from {len(chunks)} chunks")

            # Step 2: LLM Medical Data Extraction
            logger.info(f"[Medical Doc {doc_id}] Step 2: LLM extracting structured medical data")
            medical_json = extract_medical_json(
                full_text,
                model=settings.DEFAULT_LLM_MODEL
            )
            logger.info(f"[Medical Doc {doc_id}] Medical data extracted successfully")

            # Step 3: Calculate Preliminary Risk Score
            logger.info(f"[Medical Doc {doc_id}] Step 3: Calculating preliminary risk score")
            risk_data = calculate_risk(medical_json)
            logger.info(f"[Medical Doc {doc_id}] Risk: {risk_data['risk_level']} ({risk_data['risk_score']}/100)")

            # Step 4: Generate Clinical Summary
            logger.info(f"[Medical Doc {doc_id}] Step 4: Generating clinical summary")
            clinical_summary = generate_clinical_summary(
                medical_json,
                model=settings.DEFAULT_LLM_MODEL
            )

            # Step 5: Generate Airport Summary
            logger.info(f"[Medical Doc {doc_id}] Step 5: Generating airport screening summary")
            airport_summary = generate_airport_summary(
                medical_json,
                risk_data,
                model=settings.DEFAULT_LLM_MODEL
            )

            # Step 6: Save all results
            duration_ms = int((time.time() - start_time) * 1000)

            doc.extracted_json = medical_json
            doc.clinical_summary = clinical_summary
            doc.airport_summary = airport_summary
            doc.preliminary_risk_score = risk_data['risk_score']
            doc.preliminary_risk_level = risk_data['risk_level']
            doc.extraction_status = "success"
            doc.extraction_duration_ms = duration_ms
            doc.llm_model_used = settings.DEFAULT_LLM_MODEL

            await self.db.commit()

            logger.info(f"[Medical Doc {doc_id}] ✅ Extraction complete in {duration_ms}ms")

        except Exception as e:
            logger.error(f"[Medical Doc {doc_id}] ❌ Extraction failed: {str(e)}", exc_info=True)

            doc.extraction_status = "failed"
            doc.error_message = str(e)[:1000]  # Limit error message length
            await self.db.commit()

    async def get_autofill_data(self, traveler_id: int) -> Dict[str, Any]:
        """
        Get latest medical extraction for form auto-fill.

        Args:
            traveler_id: User ID

        Returns:
            Dict with extracted data formatted for form auto-fill
        """
        # Get most recent successful extraction
        result = await self.db.execute(
            select(MedicalDocument)
            .where(MedicalDocument.traveler_id == traveler_id)
            .where(MedicalDocument.extraction_status == "success")
            .order_by(MedicalDocument.uploaded_at.desc())
            .limit(1)
        )
        doc = result.scalar_one_or_none()

        if not doc or not doc.extracted_json:
            return {
                "has_medical_document": False,
                "extracted_data": None,
                "temperature": None,
                "heart_rate": None,
                "oxygen_saturation": None,
                "symptoms": {},
                "notes_suggestion": None
            }

        extracted = doc.extracted_json
        vitals = extracted.get("real_time_iot_vitals", {})
        symptoms = extracted.get("active_symptoms", {})

        # Format for mobile app form
        return {
            "has_medical_document": True,
            "extracted_data": extracted,

            # Form field suggestions
            "temperature": vitals.get("temperature_celsius"),
            "heart_rate": int(vitals.get("heart_rate_bpm")) if vitals.get("heart_rate_bpm") else None,
            "oxygen_saturation": vitals.get("spo2_percentage"),
            "blood_pressure_systolic": int(vitals.get("systolic_bp")) if vitals.get("systolic_bp") else None,
            "blood_pressure_diastolic": int(vitals.get("diastolic_bp")) if vitals.get("diastolic_bp") else None,

            # Symptoms (convert to checkbox format)
            "symptoms": {
                "fever": symptoms.get("fever", False),
                "cough": symptoms.get("cough", False),
                "breathing_difficulty": symptoms.get("breathing_difficulty", False),
                "nausea": symptoms.get("nausea", False),
                "vomiting": symptoms.get("vomiting", False),
                "diarrhea": symptoms.get("diarrhea", False),
                "muscle_pain": symptoms.get("muscle_pain", False),
                "fatigue": symptoms.get("fatigue", False),
            },

            # Agent notes suggestion
            "notes_suggestion": f"Data auto-filled from medical document uploaded on {doc.uploaded_at.strftime('%Y-%m-%d %H:%M')}. "
                               f"Preliminary risk: {doc.preliminary_risk_level}."
        }
