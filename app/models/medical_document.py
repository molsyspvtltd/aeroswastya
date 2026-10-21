"""
Medical Document Model
Stores uploaded medical PDFs with LLM-extracted structured data
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class MedicalDocument(Base):
    """
    Medical documents uploaded by agents for automated data extraction.

    Workflow:
    1. Agent uploads PDF
    2. Background task extracts text
    3. LLM extracts structured medical data
    4. Risk engine calculates preliminary score
    5. Clinical and airport summaries generated
    """
    __tablename__ = "medical_documents"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    file_id = Column(String(255), unique=True, nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size_bytes = Column(Integer)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)  # Agent who uploaded

    # Extraction Status
    extraction_status = Column(
        String(50),
        default="pending",
        nullable=False,
        index=True
    )  # pending, processing, success, failed
    processed_at = Column(DateTime(timezone=True))
    error_message = Column(Text)

    # Extracted Data
    extracted_json = Column(JSON)  # Structured medical data matching schema

    # AI-Generated Summaries
    clinical_summary = Column(Text)  # For medical staff
    airport_summary = Column(Text)  # For agents

    # Preliminary Risk (from rule engine only)
    preliminary_risk_score = Column(Integer)  # 0-100
    preliminary_risk_level = Column(String(20))  # LOW/MODERATE/HIGH/CRITICAL

    # Metadata
    extraction_duration_ms = Column(Integer)  # Performance tracking
    llm_model_used = Column(String(100))  # Which LLM model was used

    # Relationships
    traveler = relationship("User", foreign_keys=[traveler_id], back_populates="medical_documents")
    uploader = relationship("User", foreign_keys=[uploaded_by])

    def __repr__(self):
        return f"<MedicalDocument(id={self.id}, traveler_id={self.traveler_id}, status={self.extraction_status})>"
