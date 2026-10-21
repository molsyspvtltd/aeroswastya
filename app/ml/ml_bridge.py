"""
ML Bridge - Integration Point for Intern's ML Module

This bridge provides fallback implementations until intern delivers the real ML module.
Integration is a simple 4-line swap - no other files need changes.

INTERN WILL DELIVER:
- predict_risk()
- analyse_trends()
- detect_anomaly()
- generate_clinical_summary()

All functions follow the contract defined in Aerosheild_Intern_ML_Tasks.docx
"""
from typing import Dict, List, Optional


class MLBridge:
    """
    ML Module Bridge

    Current: Uses fallback rule-based implementations
    Future: Swap to intern's trained ML models

    Integration Steps (when intern delivers):
    1. Uncomment the real imports below
    2. Comment out the fallback methods
    3. Update __init__ to use real ML classes
    4. Test with existing integration tests (no other changes needed!)
    """

    def __init__(self):
        """
        Initialize ML bridge

        BEFORE INTERN DELIVERY:
        self.use_fallback = True

        AFTER INTERN DELIVERY (uncomment these lines):
        # from app.ml.intern_module.risk_predictor import RiskPredictor
        # from app.ml.intern_module.trend_analyzer import TrendAnalyzer
        # from app.ml.intern_module.anomaly_detector import AnomalyDetector
        # from app.ml.intern_module.clinical_summarizer import ClinicalSummarizer
        #
        # self.risk_predictor = RiskPredictor()
        # self.trend_analyzer = TrendAnalyzer()
        # self.anomaly_detector = AnomalyDetector()
        # self.clinical_summarizer = ClinicalSummarizer()
        # self.use_fallback = False
        """
        self.use_fallback = True
        print("WARNING: ML Bridge using fallback implementations (intern module not integrated yet)")

    # ============== PUBLIC INTERFACE (CALLED BY CHECKPOINT SERVICE) ==============

    def predict_risk(
        self,
        icd10_codes: List[str],
        vitals: Dict[str, float],
        swab_result: Optional[str],
        journey_history: List[Dict]
    ) -> Dict:
        """
        Predict risk score (0.0 to 1.0)

        Args:
            icd10_codes: List of ICD-10 codes
            vitals: Dict with temperature, heart_rate, spo2
            swab_result: POSITIVE/NEGATIVE/PENDING
            journey_history: Previous checkpoint data

        Returns:
            Dict with risk_score, risk_level, shap_explanations

        INTERN'S IMPLEMENTATION:
        return self.risk_predictor.predict(icd10_codes, vitals, swab_result, journey_history)
        """
        if self.use_fallback:
            return self._fallback_predict_risk(icd10_codes, vitals, swab_result, journey_history)
        else:
            # TODO: Uncomment when intern delivers
            # return self.risk_predictor.predict(icd10_codes, vitals, swab_result, journey_history)
            pass

    def analyse_trends(
        self,
        traveler_id: int,
        journey_history: List[Dict]
    ) -> Dict:
        """
        Analyze health trends across checkpoints

        Args:
            traveler_id: Traveler ID
            journey_history: Previous checkpoint data

        Returns:
            Dict with trend (STABLE/IMPROVING/DETERIORATING), confidence

        INTERN'S IMPLEMENTATION:
        return self.trend_analyzer.analyse(traveler_id, journey_history)
        """
        if self.use_fallback:
            return self._fallback_analyse_trends(traveler_id, journey_history)
        else:
            # TODO: Uncomment when intern delivers
            # return self.trend_analyzer.analyse(traveler_id, journey_history)
            pass

    def detect_anomaly(
        self,
        vitals: Dict[str, float],
        traveler_id: int
    ) -> Dict:
        """
        Detect anomalies in vitals

        Args:
            vitals: Current vitals
            traveler_id: Traveler ID

        Returns:
            Dict with anomalies_detected (bool), anomaly_score

        INTERN'S IMPLEMENTATION:
        return self.anomaly_detector.detect(vitals, traveler_id)
        """
        if self.use_fallback:
            return self._fallback_detect_anomaly(vitals, traveler_id)
        else:
            # TODO: Uncomment when intern delivers
            # return self.anomaly_detector.detect(vitals, traveler_id)
            pass

    def generate_clinical_summary(
        self,
        icd10_codes: List[str],
        vitals: Dict[str, float],
        risk_score: float,
        trend: str,
        anomalies: bool
    ) -> str:
        """
        Generate clinical summary using LLM

        Args:
            icd10_codes: List of ICD-10 codes
            vitals: Current vitals
            risk_score: ML risk score
            trend: Health trend
            anomalies: Anomalies detected

        Returns:
            Clinical summary string (2-3 sentences)

        INTERN'S IMPLEMENTATION:
        return self.clinical_summarizer.generate(icd10_codes, vitals, risk_score, trend, anomalies)
        """
        if self.use_fallback:
            return self._fallback_clinical_summary(icd10_codes, vitals, risk_score, trend, anomalies)
        else:
            # TODO: Uncomment when intern delivers
            # return self.clinical_summarizer.generate(icd10_codes, vitals, risk_score, trend, anomalies)
            pass

    # ============== FALLBACK IMPLEMENTATIONS (RULE-BASED) ==============

    def _fallback_predict_risk(
        self,
        icd10_codes: List[str],
        vitals: Dict[str, float],
        swab_result: Optional[str],
        journey_history: List[Dict]
    ) -> Dict:
        """Rule-based risk scoring (until ML model is ready)"""

        risk_score = 0.0

        # Factor 1: ICD-10 severity
        if "A98.4" in icd10_codes:  # Ebola
            risk_score += 0.7
        if "R58" in icd10_codes:  # Hemorrhage
            risk_score += 0.2
        if "K92.1" in icd10_codes:  # Blood in stool
            risk_score += 0.15

        # Factor 2: Temperature
        temp = vitals.get("temperature", 36.6)
        if temp >= 39.0:
            risk_score += 0.3
        elif temp >= 38.0:
            risk_score += 0.15

        # Factor 3: Swab result
        if swab_result == "POSITIVE":
            risk_score += 0.5

        # Factor 4: Journey history (worsening trend)
        if len(journey_history) >= 2:
            temps = [cp.get("temperature", 36.6) for cp in journey_history]
            if temps[-1] > temps[0] + 1.0:  # Temperature increased by 1°C+
                risk_score += 0.1

        # Cap at 1.0
        risk_score = min(risk_score, 1.0)

        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "HIGH"
        elif risk_score >= 0.4:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        return {
            "risk_score": round(risk_score, 3),
            "risk_level": risk_level,
            "shap_explanations": [
                {"feature": "icd10_codes", "contribution": 0.4},
                {"feature": "temperature", "contribution": 0.3},
                {"feature": "swab_result", "contribution": 0.2},
                {"feature": "journey_history", "contribution": 0.1}
            ]
        }

    def _fallback_analyse_trends(
        self,
        traveler_id: int,
        journey_history: List[Dict]
    ) -> Dict:
        """Rule-based trend analysis"""

        if len(journey_history) < 2:
            return {
                "trend": "STABLE",
                "confidence": 0.5,
                "message": "Insufficient data for trend analysis"
            }

        # Compare first and last checkpoint
        first = journey_history[0]
        last = journey_history[-1]

        temp_delta = last.get("temperature", 36.6) - first.get("temperature", 36.6)
        risk_delta = last.get("risk_score", 0.0) - first.get("risk_score", 0.0)

        # Determine trend
        if temp_delta > 1.0 or risk_delta > 0.2:
            trend = "DETERIORATING"
            confidence = 0.8
        elif temp_delta < -0.5 and risk_delta < -0.1:
            trend = "IMPROVING"
            confidence = 0.7
        else:
            trend = "STABLE"
            confidence = 0.6

        return {
            "trend": trend,
            "confidence": confidence,
            "temp_delta": round(temp_delta, 1),
            "risk_delta": round(risk_delta, 2)
        }

    def _fallback_detect_anomaly(
        self,
        vitals: Dict[str, float],
        traveler_id: int
    ) -> Dict:
        """Rule-based anomaly detection"""

        anomalies = []

        temp = vitals.get("temperature", 36.6)
        hr = vitals.get("heart_rate", 72)
        spo2 = vitals.get("spo2", 98)

        # Temperature anomalies
        if temp > 40.0 or temp < 35.0:
            anomalies.append("temperature_critical")
        elif temp > 38.5:
            anomalies.append("fever")

        # Heart rate anomalies
        if hr > 120 or hr < 50:
            anomalies.append("heart_rate_abnormal")

        # SpO2 anomalies
        if spo2 < 90:
            anomalies.append("hypoxemia")

        return {
            "anomalies_detected": len(anomalies) > 0,
            "anomaly_score": min(len(anomalies) * 0.3, 1.0),
            "anomalies": anomalies
        }

    def _fallback_clinical_summary(
        self,
        icd10_codes: List[str],
        vitals: Dict[str, float],
        risk_score: float,
        trend: str,
        anomalies: bool
    ) -> str:
        """Rule-based clinical summary generation"""

        temp = vitals.get("temperature", 36.6)
        hr = vitals.get("heart_rate", 72)
        spo2 = vitals.get("spo2", 98)

        # Build summary
        parts = []

        # Vitals summary
        parts.append(f"Vitals: Temperature {temp}°C, HR {hr} bpm, SpO2 {spo2}%.")

        # Risk assessment
        if risk_score >= 0.7:
            parts.append("HIGH RISK - Immediate medical evaluation required.")
        elif risk_score >= 0.4:
            parts.append("MEDIUM RISK - Close monitoring recommended.")
        else:
            parts.append("LOW RISK - Routine screening.")

        # Trend
        if trend == "DETERIORATING":
            parts.append("Health condition is deteriorating across checkpoints.")
        elif trend == "IMPROVING":
            parts.append("Health condition is improving.")

        # Anomalies
        if anomalies:
            parts.append("Anomalies detected in vital signs.")

        # ICD-10 highlights
        if "A98.4" in icd10_codes:
            parts.append("⚠️ EBOLA SUSPECTED - Escalate immediately.")
        elif "R58" in icd10_codes or "K92.1" in icd10_codes:
            parts.append("Hemorrhagic symptoms present - further investigation needed.")

        return " ".join(parts)
