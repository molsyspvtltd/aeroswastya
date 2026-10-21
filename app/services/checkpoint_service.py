"""
Checkpoint Orchestration Service - CORE ENGINE
14-step flow for processing health screenings across 3 checkpoints
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import Dict, List, Optional
from app.models.db_models import (
    HealthRecord,
    User,
    Checkpoint,
    CheckpointStatus,
    UserRole
)
from app.schemas.checkpoint_schemas import (
    CheckpointSubmitRequest,
    CheckpointResponse,
    RiskAssessment,
    TrendAnalysis
)
from app.services.icd10_service import ICD10Service
from app.services.alert_service import AlertService
from app.services.case_service import CaseService
from app.ml.ml_bridge import MLBridge
from app.steg.steg_stub import StegStub
from fastapi import HTTPException, status
import redis.asyncio as redis


class CheckpointService:
    """
    Core checkpoint processing engine

    14-Step Flow:
    1. Validate traveler and checkpoint
    2. Build ICD-10 codes from symptoms
    3. Compress to payload
    4. Fetch journey history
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

    def __init__(self, db: AsyncSession, redis_conn: redis.Redis, agent_id: int):
        self.db = db
        self.redis = redis_conn
        self.agent_id = agent_id
        self.ml_bridge = MLBridge()
        self.steg_stub = StegStub()

    async def process_checkpoint(
        self,
        request: CheckpointSubmitRequest
    ) -> CheckpointResponse:
        """
        Main orchestration method - processes health screening

        Args:
            request: Checkpoint submission data

        Returns:
            CheckpointResponse with status, risk, and actions taken
        """

        # ============== STEP 1: VALIDATE ==============
        traveler = await self._validate_traveler(request.traveler_id)
        checkpoint = await self._validate_checkpoint(request.checkpoint_id)

        # ============== STEP 2: BUILD ICD-10 CODES ==============
        symptoms_dict = request.symptoms.dict()
        icd10_codes = ICD10Service.symptoms_to_icd10(symptoms_dict)

        # ============== STEP 3: COMPRESS PAYLOAD ==============
        vitals = {
            "temperature": request.temperature,
            "heart_rate": request.heart_rate or 0,
            "spo2": request.oxygen_saturation or 0
        }

        # Temporary status (will be determined in step 9)
        temp_status = "GREEN"

        icd10_payload = ICD10Service.compress(
            pnr=request.pnr,
            traveler_id=request.traveler_id,
            checkpoint_code=checkpoint.code,
            icd10_codes=icd10_codes,
            vitals=vitals,
            swab_result=request.swab_test_result,
            checkpoint_status=temp_status
        )

        # ============== STEP 4: FETCH JOURNEY HISTORY ==============
        journey_history = await self._get_journey_history(request.traveler_id, request.pnr)

        # ============== STEP 5: ML RISK SCORING ==============
        ml_risk_result = self.ml_bridge.predict_risk(
            icd10_codes=icd10_codes,
            vitals=vitals,
            swab_result=request.swab_test_result,
            journey_history=journey_history
        )

        risk_score = ml_risk_result["risk_score"]

        # ============== STEP 6: TREND ANALYSIS ==============
        trend_result = self.ml_bridge.analyse_trends(
            traveler_id=request.traveler_id,
            journey_history=journey_history
        )

        # ============== STEP 7: ANOMALY DETECTION ==============
        anomaly_result = self.ml_bridge.detect_anomaly(
            vitals=vitals,
            traveler_id=request.traveler_id
        )

        # ============== STEP 8: CLINICAL SUMMARY (LLM) ==============
        clinical_summary = self.ml_bridge.generate_clinical_summary(
            icd10_codes=icd10_codes,
            vitals=vitals,
            risk_score=risk_score,
            trend=trend_result["trend"],
            anomalies=anomaly_result["anomalies_detected"]
        )

        # ============== STEP 9: DETERMINE CHECKPOINT STATUS ==============
        checkpoint_status = self._determine_status(
            risk_score=risk_score,
            swab_result=request.swab_test_result,
            icd10_codes=icd10_codes,
            anomalies_detected=anomaly_result["anomalies_detected"]
        )

        # ============== STEP 10: SAVE HEALTH RECORD ==============
        health_record = HealthRecord(
            traveler_id=request.traveler_id,
            checkpoint_id=request.checkpoint_id,
            pnr=request.pnr,
            temperature=request.temperature,
            weight=request.weight,
            blood_pressure_systolic=request.blood_pressure_systolic,
            blood_pressure_diastolic=request.blood_pressure_diastolic,
            heart_rate=request.heart_rate,
            oxygen_saturation=request.oxygen_saturation,
            symptoms=symptoms_dict,
            icd10_payload=icd10_payload,
            swab_test_result=request.swab_test_result,
            ml_risk_score=risk_score,
            checkpoint_status=checkpoint_status,
            screened_by_agent_id=self.agent_id,
            notes=request.notes
        )

        self.db.add(health_record)
        await self.db.commit()
        await self.db.refresh(health_record)

        # ============== STEP 11: TRIGGER STEG EMBEDDING (STUB) ==============
        steg_triggered = self.steg_stub.trigger_embed(
            traveler_id=request.traveler_id,
            health_record_id=health_record.id,
            payload=icd10_payload
        )

        # ============== STEP 12: TRIGGER ALERTS ==============
        alert_triggered = False
        if checkpoint_status in [CheckpointStatus.AMBER, CheckpointStatus.RED]:
            alert_service = AlertService(self.db, self.redis)
            await alert_service.trigger_alert(
                traveler_id=request.traveler_id,
                health_record_id=health_record.id,
                alert_type=f"{checkpoint_status.value}_ALERT",
                severity=5 if checkpoint_status == CheckpointStatus.RED else 3,
                message=f"{checkpoint_status.value} alert: {clinical_summary[:200]}"
            )
            alert_triggered = True

        # ============== STEP 13: AUTO-CREATE CASE IF RED ==============
        case_id = None
        if checkpoint_status == CheckpointStatus.RED:
            case_service = CaseService(self.db)
            case = await case_service.create_case(
                traveler_id=request.traveler_id,
                health_record_id=health_record.id,
                severity=5,
                title=f"RED Alert - {traveler.full_name} - {checkpoint.name}",
                description=clinical_summary
            )
            case_id = case.id

        # ============== STEP 14: AUDIT LOG ==============
        # (Implemented in main.py middleware)

        # ============== BUILD RESPONSE ==============
        return CheckpointResponse(
            health_record_id=health_record.id,
            checkpoint_status=checkpoint_status,
            risk_assessment=RiskAssessment(
                risk_score=risk_score,
                risk_level=ml_risk_result["risk_level"],
                shap_explanations=ml_risk_result.get("shap_explanations")
            ),
            trend_analysis=TrendAnalysis(
                trend=trend_result["trend"],
                anomalies_detected=anomaly_result["anomalies_detected"],
                confidence=trend_result.get("confidence", 0.0)
            ),
            clinical_summary=clinical_summary,
            icd10_payload=icd10_payload,
            alert_triggered=alert_triggered,
            case_created=case_id,
            message=f"Checkpoint processed - Status: {checkpoint_status.value}"
        )

    # ============== HELPER METHODS ==============

    async def _validate_traveler(self, traveler_id: int) -> User:
        """Validate traveler exists and has TRAVELER role"""
        result = await self.db.execute(
            select(User).where(
                and_(
                    User.id == traveler_id,
                    User.role == UserRole.TRAVELER,
                    User.is_active == True
                )
            )
        )
        traveler = result.scalar_one_or_none()

        if not traveler:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Active traveler with ID {traveler_id} not found"
            )

        return traveler

    async def _validate_checkpoint(self, checkpoint_id: int) -> Checkpoint:
        """Validate checkpoint exists and is active"""
        result = await self.db.execute(
            select(Checkpoint).where(
                and_(
                    Checkpoint.id == checkpoint_id,
                    Checkpoint.is_active == True
                )
            )
        )
        checkpoint = result.scalar_one_or_none()

        if not checkpoint:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Active checkpoint with ID {checkpoint_id} not found"
            )

        return checkpoint

    async def _get_journey_history(self, traveler_id: int, pnr: str) -> List[Dict]:
        """Fetch previous checkpoints for this traveler/PNR"""
        result = await self.db.execute(
            select(HealthRecord)
            .where(
                and_(
                    HealthRecord.traveler_id == traveler_id,
                    HealthRecord.pnr == pnr
                )
            )
            .order_by(HealthRecord.created_at.asc())
        )
        records = result.scalars().all()

        journey = []
        for record in records:
            journey.append({
                "checkpoint_id": record.checkpoint_id,
                "temperature": record.temperature,
                "heart_rate": record.heart_rate,
                "checkpoint_status": record.checkpoint_status.value,
                "risk_score": record.ml_risk_score,
                "screened_at": record.created_at.isoformat()
            })

        return journey

    def _determine_status(
        self,
        risk_score: float,
        swab_result: Optional[str],
        icd10_codes: List[str],
        anomalies_detected: bool
    ) -> CheckpointStatus:
        """
        Determine final checkpoint status based on multiple factors

        Logic:
        - POSITIVE swab = RED (overrides everything)
        - A98.4 (Ebola) code = RED
        - Risk score >= 0.7 = RED
        - Risk score >= 0.4 OR anomalies = AMBER
        - Otherwise = GREEN
        """
        # Rule 1: POSITIVE swab result
        if swab_result and swab_result.upper() == "POSITIVE":
            return CheckpointStatus.RED

        # Rule 2: Ebola ICD-10 code present
        if "A98.4" in icd10_codes:
            return CheckpointStatus.RED

        # Rule 3: High risk score
        if risk_score >= 0.7:
            return CheckpointStatus.RED

        # Rule 4: Medium risk or anomalies
        if risk_score >= 0.4 or anomalies_detected:
            return CheckpointStatus.AMBER

        # Rule 5: Default to GREEN
        return CheckpointStatus.GREEN

    async def get_journey_for_traveler(
        self,
        traveler_id: int
    ) -> List[Dict]:
        """Get all checkpoints for a traveler (any PNR)"""
        result = await self.db.execute(
            select(HealthRecord, Checkpoint)
            .join(Checkpoint, HealthRecord.checkpoint_id == Checkpoint.id)
            .where(HealthRecord.traveler_id == traveler_id)
            .order_by(HealthRecord.created_at.asc())
        )

        records = result.all()

        journey = []
        for health_record, checkpoint in records:
            # Parse ICD-10 codes from payload
            try:
                expanded = ICD10Service.expand(health_record.icd10_payload)
                icd10_codes = expanded["icd10_codes"]
            except:
                icd10_codes = []

            journey.append({
                "checkpoint_id": checkpoint.id,
                "checkpoint_name": checkpoint.name,
                "checkpoint_code": checkpoint.code,
                "screened_at": health_record.created_at.isoformat(),
                "temperature": health_record.temperature,
                "checkpoint_status": health_record.checkpoint_status.value,
                "risk_score": health_record.ml_risk_score,
                "icd10_codes": icd10_codes
            })

        return journey

    async def calculate_dual_risk(
        self,
        health_record_id: int,
        health_data: Dict
    ):
        """
        Calculate BOTH ML and Rule-based risk scores (dual scoring).

        This combines:
        - Your Random Forest ML model (data-driven, learns patterns)
        - Intern's deterministic risk engine (medical guidelines, explainable)

        Benefits:
        - Explainability for medical staff ("Why RED?")
        - Confidence indicator (if both agree = high confidence)
        - Catch edge cases ML might miss

        Args:
            health_record_id: ID of health record
            health_data: Dict with vitals, symptoms, exposure, labs

        Returns:
            RiskBreakdown record with both scores
        """
        from app.models.risk_breakdown import RiskBreakdown
        from app.ml.risk_engine import calculate_risk

        # 1. ML Risk Score (Your existing Random Forest model)
        ml_bridge = MLBridge(self.db)
        ml_result = await ml_bridge.predict_risk(health_data)
        ml_risk_score = ml_result['risk_score']  # 0.0 - 1.0
        ml_confidence = ml_result.get('confidence', 0.8)
        ml_breakdown = ml_result.get('feature_importances', {})

        # Determine ML risk level
        if ml_risk_score >= 0.75:
            ml_risk_level = "CRITICAL"
        elif ml_risk_score >= 0.50:
            ml_risk_level = "HIGH"
        elif ml_risk_score >= 0.25:
            ml_risk_level = "MODERATE"
        else:
            ml_risk_level = "LOW"

        # 2. Rule-Based Risk Score (Intern's deterministic engine)
        rule_result = calculate_risk(health_data)
        rule_risk_score = rule_result['risk_score']  # 0 - 100
        rule_risk_level = rule_result['risk_level']
        rule_color = rule_result['color']
        rule_breakdown = rule_result['breakdown']
        rule_recommendations = rule_result['recommendations']

        # 3. Combine Scores (Weighted Average: 60% ML + 40% Rules)
        ml_normalized = ml_risk_score  # Already 0-1
        rule_normalized = rule_risk_score / 100  # Convert to 0-1
        final_risk_score = (ml_normalized * 0.6) + (rule_normalized * 0.4)

        # Determine final level
        if final_risk_score >= 0.75:
            final_risk_level = "CRITICAL"
            final_color = "red"
        elif final_risk_score >= 0.50:
            final_risk_level = "HIGH"
            final_color = "amber"
        elif final_risk_score >= 0.25:
            final_risk_level = "MODERATE"
            final_color = "amber"
        else:
            final_risk_level = "LOW"
            final_color = "green"

        # 4. Calculate Agreement Metrics
        level_priority = {"LOW": 0, "MODERATE": 1, "HIGH": 2, "CRITICAL": 3}
        models_agree = (level_priority[ml_risk_level] == level_priority[rule_risk_level])

        score_difference = abs(ml_normalized - rule_normalized)

        if models_agree and score_difference < 0.15:
            confidence_level = "high"
        elif score_difference < 0.30:
            confidence_level = "medium"
        else:
            confidence_level = "low"

        # 5. Save to database
        risk_breakdown = RiskBreakdown(
            health_record_id=health_record_id,
            # ML
            ml_risk_score=ml_risk_score,
            ml_confidence=ml_confidence,
            ml_risk_level=ml_risk_level,
            ml_breakdown=ml_breakdown,
            # Rules
            rule_risk_score=rule_risk_score,
            rule_risk_level=rule_risk_level,
            rule_color=rule_color,
            rule_breakdown=rule_breakdown,
            rule_recommendations=rule_recommendations,
            # Combined
            final_risk_score=final_risk_score,
            final_risk_level=final_risk_level,
            final_color=final_color,
            # Agreement
            models_agree=int(models_agree),
            confidence_level=confidence_level,
            score_difference=score_difference,
            # Weights
            ml_weight=0.6,
            rule_weight=0.4
        )

        self.db.add(risk_breakdown)
        await self.db.commit()
        await self.db.refresh(risk_breakdown)

        return risk_breakdown
