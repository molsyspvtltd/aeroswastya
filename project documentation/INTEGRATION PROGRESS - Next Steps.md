# Molsys Integration - Progress Report & Next Steps

**Date:** June 16, 2026  
**Status:** Phase 1 Complete (Core ML Files) - Backend Integration Pending

---

## ✅ COMPLETED (Phase 1 - Core ML Infrastructure)

### **1. Environment Setup**
- ✅ Added Lightning AI API key to `.env`
- ✅ Added NVIDIA API key to `.env` (optional fallback)
- ✅ Installed PyMuPDF (fitz) package for PDF processing
- ✅ Updated `app/core/config.py` to load `LIGHTNING_API_KEY`

### **2. ML Module Files Created**
- ✅ `app/ml/pdf_processor.py` - PDF text extraction (260 lines)
- ✅ `app/ml/risk_engine.py` - Deterministic risk scoring (350 lines)
- ✅ `app/ml/llm_client.py` - Lightning AI integration (300 lines)

### **3. Key Features Implemented**
- ✅ PDF text extraction with header/footer removal
- ✅ Deterministic risk scoring (0-100 with breakdown)
- ✅ LLM medical data extraction
- ✅ Clinical summary generation
- ✅ Airport summary generation
- ✅ AI questionnaire chat system

---

## 📋 REMAINING WORK (Phase 2 - Backend Integration)

### **Step 1: Create Database Models**

**File:** `app/models/medical_document.py`
```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class MedicalDocument(Base):
    """Uploaded medical PDFs with extracted data"""
    __tablename__ = "medical_documents"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_id = Column(String(255), unique=True, nullable=False)
    original_filename = Column(String(255))
    file_path = Column(String(512))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Extraction results
    extraction_status = Column(String(50), default="pending")  # pending/processing/success/failed
    extracted_json = Column(JSON)  # Full medical data
    error_message = Column(Text)
    
    # Summaries
    clinical_summary = Column(Text)
    airport_summary = Column(Text)
```

**File:** `app/models/risk_breakdown.py`
```python
from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class RiskBreakdown(Base):
    """Dual risk scoring (ML + Rules) for health records"""
    __tablename__ = "risk_breakdowns"

    id = Column(Integer, primary_key=True, index=True)
    health_record_id = Column(Integer, ForeignKey("health_records.id"), nullable=False, unique=True)
    
    # ML Model Score (Your Random Forest)
    ml_risk_score = Column(Float)  # 0.0 - 1.0
    ml_confidence = Column(Float)
    ml_breakdown = Column(JSON)  # Feature importances
    
    # Rule-Based Score (Intern's Risk Engine)
    rule_risk_score = Column(Integer)  # 0 - 100
    rule_risk_level = Column(String(20))  # LOW/MODERATE/HIGH/CRITICAL
    rule_breakdown = Column(JSON)  # Points breakdown
    rule_recommendations = Column(JSON)  # Action items
    
    # Combined Final Score
    final_risk_score = Column(Float)  # Weighted combination
    final_risk_level = Column(String(20))
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

**File:** `app/models/questionnaire_chat.py`
```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.sql import func
from app.core.database import Base

class QuestionnaireChat(Base):
    """AI health questionnaire chat sessions"""
    __tablename__ = "questionnaire_chats"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Session
    chat_id = Column(String(255), unique=True, nullable=False)
    status = Column(String(50), default="active")  # active/completed/abandoned
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Conversation
    messages = Column(JSON)  # List of {"role": "user/assistant", "content": "...", "timestamp": "..."}
    
    # Extracted Data
    extracted_data = Column(JSON)  # Medical data extracted from conversation
    risk_score = Column(Integer)
    risk_level = Column(String(20))
```

**Update:** `app/models/__init__.py`
```python
from app.models.user import User
from app.models.checkpoint import Checkpoint
from app.models.health_record import HealthRecord
from app.models.case_escalation import CaseEscalation
from app.models.medical_document import MedicalDocument  # NEW
from app.models.risk_breakdown import RiskBreakdown  # NEW
from app.models.questionnaire_chat import QuestionnaireChat  # NEW
```

---

### **Step 2: Create Alembic Migration**

```bash
cd Aviation
./venv/Scripts/alembic.exe revision --autogenerate -m "add medical extraction tables"
```

This will create: `alembic/versions/XXXX_add_medical_extraction_tables.py`

**Then run:**
```bash
./venv/Scripts/alembic.exe upgrade head
```

---

### **Step 3: Create Pydantic Schemas**

**File:** `app/schemas/medical.py`
```python
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# Medical Extraction Schema
class MedicalExtractionResult(BaseModel):
    patient_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    travel_and_exposure: Dict[str, Optional[bool]] = {}
    real_time_iot_vitals: Dict[str, Optional[float]] = {}
    active_symptoms: Dict[str, Optional[bool]] = {}
    critical_lab_markers: Dict[str, Optional[float]] = {}
    underlying_vulnerabilities: Dict[str, Optional[bool]] = {}

# Upload Request
class MedicalDocumentUpload(BaseModel):
    traveler_id: int

# Upload Response
class MedicalDocumentResponse(BaseModel):
    id: int
    file_id: str
    original_filename: str
    extraction_status: str
    uploaded_at: datetime
    extracted_json: Optional[MedicalExtractionResult] = None
    clinical_summary: Optional[str] = None
    airport_summary: Optional[str] = None

    class Config:
        from_attributes = True

# Dual Risk Response
class DualRiskResponse(BaseModel):
    ml_risk_score: float
    ml_confidence: float
    rule_risk_score: int
    rule_risk_level: str
    final_risk_score: float
    final_risk_level: str
    rule_breakdown: List[Dict[str, Any]]
    rule_recommendations: List[str]

# Questionnaire Chat
class QuestionnaireMessageRequest(BaseModel):
    message: str
    chat_id: Optional[str] = None

class QuestionnaireMessageResponse(BaseModel):
    chat_id: str
    ai_response: str
    is_complete: bool
    extracted_data: Optional[Dict] = None
    risk_score: Optional[int] = None
    risk_level: Optional[str] = None
```

---

### **Step 4: Create API Router for Medical Extraction**

**File:** `app/routers/medical.py` (simplified version)

```python
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid
import os

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.medical_document import MedicalDocument
from app.schemas.medical import MedicalDocumentResponse
from app.ml.pdf_processor import PDFProcessor
from app.ml.llm_client import extract_medical_json, generate_clinical_summary, generate_airport_summary
from app.ml.risk_engine import calculate_risk

router = APIRouter(prefix="/api/v1/medical", tags=["Medical Extraction"])

UPLOAD_DIR = "uploads/medical_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=MedicalDocumentResponse)
async def upload_medical_document(
    background_tasks: BackgroundTasks,
    traveler_id: int = Form(...),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Agent uploads traveler's medical report for extraction"""
    
    # Save file
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{file.filename}")
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Create database record
    doc = MedicalDocument(
        traveler_id=traveler_id,
        file_id=file_id,
        original_filename=file.filename,
        file_path=file_path,
        extraction_status="pending"
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    
    # Start extraction in background
    background_tasks.add_task(process_medical_document, doc.id, file_path, db)
    
    return doc


async def process_medical_document(doc_id: int, file_path: str, db: AsyncSession):
    """Background task: Extract data from PDF"""
    from sqlalchemy import select
    
    # Get document
    result = await db.execute(select(MedicalDocument).where(MedicalDocument.id == doc_id))
    doc = result.scalar_one()
    
    try:
        doc.extraction_status = "processing"
        await db.commit()
        
        # 1. Extract text from PDF
        processor = PDFProcessor()
        chunks = processor.process_pdf(file_path)
        full_text = "\n\n".join(chunk.text for chunk in chunks)
        
        # 2. Extract medical JSON
        medical_json = extract_medical_json(full_text)
        
        # 3. Calculate risk
        risk_data = calculate_risk(medical_json)
        
        # 4. Generate summaries
        clinical_summary = generate_clinical_summary(medical_json)
        airport_summary = generate_airport_summary(medical_json, risk_data)
        
        # 5. Save results
        doc.extracted_json = medical_json
        doc.clinical_summary = clinical_summary
        doc.airport_summary = airport_summary
        doc.extraction_status = "success"
        await db.commit()
        
    except Exception as e:
        doc.extraction_status = "failed"
        doc.error_message = str(e)
        await db.commit()


@router.get("/{file_id}", response_model=MedicalDocumentResponse)
async def get_medical_document(
    file_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get extracted medical data"""
    from sqlalchemy import select
    
    result = await db.execute(
        select(MedicalDocument).where(MedicalDocument.file_id == file_id)
    )
    doc = result.scalar_one_or_none()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return doc
```

---

### **Step 5: Update Checkpoint Service (Dual Risk Scoring)**

**File:** `app/services/checkpoint_service.py` (add this method)

```python
async def calculate_dual_risk(
    self,
    health_record_id: int,
    health_data: Dict
) -> RiskBreakdown:
    """
    Calculate BOTH ML and Rule-based risk scores
    
    Args:
        health_record_id: ID of health record
        health_data: Vitals and symptoms
    
    Returns:
        RiskBreakdown with both scores
    """
    from app.ml.risk_scoring import RiskScorer  # Your existing ML model
    from app.ml.risk_engine import calculate_risk  # Intern's rules
    
    # 1. ML Risk Score (Your Random Forest)
    ml_scorer = RiskScorer()
    ml_result = ml_scorer.predict(health_data)
    ml_risk_score = ml_result['risk_score']
    ml_confidence = ml_result['confidence']
    ml_breakdown = ml_result.get('feature_importances', {})
    
    # 2. Rule-Based Risk Score (Intern's Engine)
    rule_result = calculate_risk(health_data)
    rule_risk_score = rule_result['risk_score']
    rule_risk_level = rule_result['risk_level']
    rule_breakdown = rule_result['breakdown']
    rule_recommendations = rule_result['recommendations']
    
    # 3. Combine Scores (Weighted Average)
    # You can adjust weights: 60% ML + 40% Rules
    final_risk_score = (ml_risk_score * 60 + (rule_risk_score / 100) * 40) / 100
    
    # Determine final level
    if final_risk_score >= 0.75:
        final_risk_level = "CRITICAL"
    elif final_risk_score >= 0.50:
        final_risk_level = "HIGH"
    elif final_risk_score >= 0.25:
        final_risk_level = "MODERATE"
    else:
        final_risk_level = "LOW"
    
    # 4. Save to database
    risk_breakdown = RiskBreakdown(
        health_record_id=health_record_id,
        ml_risk_score=ml_risk_score,
        ml_confidence=ml_confidence,
        ml_breakdown=ml_breakdown,
        rule_risk_score=rule_risk_score,
        rule_risk_level=rule_risk_level,
        rule_breakdown=rule_breakdown,
        rule_recommendations=rule_recommendations,
        final_risk_score=final_risk_score,
        final_risk_level=final_risk_level
    )
    
    self.db.add(risk_breakdown)
    await self.db.commit()
    await self.db.refresh(risk_breakdown)
    
    return risk_breakdown
```

---

### **Step 6: Register New Router**

**File:** `app/main.py`

```python
from app.routers import auth, icd10, checkpoint, wearable, admin, medical  # ADD medical

app.include_router(medical.router)  # ADD THIS LINE
```

---

### **Step 7: Test Backend**

```bash
# Start backend
cd Aviation
./start-backend.bat

# Open Swagger UI
http://localhost:8000/docs

# Test endpoints:
POST /api/v1/medical/upload - Upload a sample blood report PDF
GET /api/v1/medical/{file_id} - Check extraction status
```

---

## 📱 MOBILE APP INTEGRATION (Phase 3)

### **Required Steps:**

1. **Install react-native-document-picker**
```bash
cd mobile
npm install react-native-document-picker
npx pod-install  # iOS only
```

2. **Create API client methods** (`mobile/src/api/medical.api.ts`)
3. **Update HealthEntryFormScreen** - Add "Upload Medical Report" button
4. **Update RiskDisplayScreen** - Show dual risk breakdown
5. **Create QuestionnaireScreen** - AI chat interface
6. **Add Questionnaire tab** to Traveler navigation

**Estimated Time:** 4-6 hours

---

## 🎯 TESTING CHECKLIST

- [ ] Backend starts without errors
- [ ] Upload endpoint accepts PDF files
- [ ] PDF text extraction works
- [ ] LLM medical extraction returns valid JSON
- [ ] Risk engine calculates 0-100 score
- [ ] Dual risk scoring combines ML + Rules
- [ ] Mobile app can upload PDFs
- [ ] Form auto-fills from extracted data
- [ ] AI questionnaire chat works
- [ ] Risk breakdown displays both scores

---

## 💰 COST ESTIMATE

**Lightning AI API:**
- $0.15 per 1M tokens
- PDF extraction: ~2,000 tokens = $0.0003 per document
- **1,000 travelers/day = $0.30/day = $9/month**

Very affordable for prototyping!

---

## 🚀 NEXT SESSION PLAN

**Option A: Continue Integration (Recommended)**
1. Create database models (15 min)
2. Run Alembic migration (5 min)
3. Create medical router (30 min)
4. Test PDF upload + extraction (15 min)
5. Start mobile app integration (45 min)

**Option B: Test Current State First**
1. Test your existing mobile app
2. Come back to integration later

**MY RECOMMENDATION:** Continue now! We're 40% done. The core ML files are ready. Just need to wire up the API endpoints and mobile UI.

---

**Status:** Ready to continue! Let me know when you want to proceed. 🚀
