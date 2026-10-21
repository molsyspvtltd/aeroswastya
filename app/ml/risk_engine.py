"""
Deterministic Medical Risk Scoring Engine
Adapted from Molsys Summarizer for AeroHealth Sentinel

Calculates risk score (0-100) based on strict medical guidelines.

Risk Levels:
  0-25:   LOW       - Cleared for travel
  26-50:  MODERATE  - Health advisory
  51-75:  HIGH      - Medical clearance required
  76-100: CRITICAL  - Immediate attention needed
"""
from typing import Dict, Any, List


def _is_true(val: Any) -> bool:
    """Convert various truthy values to boolean."""
    if val is None:
        return False
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        return val.lower() in ["true", "yes", "1", "y"]
    return bool(val)


def _get_float(val: Any) -> float:
    """Safely extract float from various formats (handles units, ranges)."""
    if val is None:
        return None
    try:
        if isinstance(val, str):
            # Clean up strings like "< 90" or "98%" or "36.5 C"
            cleaned = ''.join(c for c in val if c.isdigit() or c == '.')
            return float(cleaned) if cleaned else None
        return float(val)
    except (ValueError, TypeError):
        return None


def calculate_risk(medical_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate deterministic risk score from medical extraction JSON.

    Args:
        medical_json: Structured medical data with keys:
            - travel_and_exposure
            - real_time_iot_vitals
            - active_symptoms
            - critical_lab_markers
            - underlying_vulnerabilities

    Returns:
        Dict with:
            - risk_score: 0-100
            - risk_level: LOW/MODERATE/HIGH/CRITICAL
            - breakdown: List of factors and points assigned
            - recommendations: List of action items
    """
    score = 0
    breakdown = []
    recommendations = []

    # Safely extract sub-dictionaries
    exposure = medical_json.get("travel_and_exposure", {}) or {}
    vitals = medical_json.get("real_time_iot_vitals", {}) or {}
    symptoms = medical_json.get("active_symptoms", {}) or {}
    labs = medical_json.get("critical_lab_markers", {}) or {}
    vulnerabilities = medical_json.get("underlying_vulnerabilities", {}) or {}

    # ========== 1. BASE MULTIPLIERS (EXPOSURE) ==========

    has_transit = _is_true(exposure.get("high_risk_transit_21_days"))
    if has_transit:
        score += 30
        breakdown.append({
            "factor": "High-risk transit in last 21 days",
            "points": 30,
            "severity": "high"
        })

    if _is_true(exposure.get("contact_with_sick_individuals")):
        score += 25
        breakdown.append({
            "factor": "Contact with sick individuals",
            "points": 25,
            "severity": "high"
        })

    # ========== 2. SYMPTOM PENALTIES ==========

    # CRITICAL: Unexplained bleeding (potential hemorrhagic fever)
    has_bleeding = _is_true(symptoms.get("unexplained_bleeding_or_bruising"))
    if has_bleeding:
        if has_transit:
            # CRITICAL OVERRIDE: Bleeding + high-risk travel = immediate flag
            score += 100
            breakdown.append({
                "factor": "Unexplained bleeding + high-risk transit (CRITICAL OVERRIDE)",
                "points": 100,
                "severity": "critical"
            })
        else:
            score += 40
            breakdown.append({
                "factor": "Unexplained bleeding or bruising",
                "points": 40,
                "severity": "high"
            })

    if _is_true(symptoms.get("sudden_fever")):
        score += 20
        breakdown.append({
            "factor": "Sudden onset fever",
            "points": 20,
            "severity": "medium"
        })

    if _is_true(symptoms.get("gastrointestinal_distress")):
        score += 15
        breakdown.append({
            "factor": "Gastrointestinal distress",
            "points": 15,
            "severity": "medium"
        })

    # Additional symptoms from AeroHealth schema
    if _is_true(symptoms.get("cough")):
        score += 10
        breakdown.append({
            "factor": "Persistent cough",
            "points": 10,
            "severity": "low"
        })

    if _is_true(symptoms.get("breathing_difficulty")):
        score += 20
        breakdown.append({
            "factor": "Breathing difficulty",
            "points": 20,
            "severity": "high"
        })

    if _is_true(symptoms.get("nausea")):
        score += 8
        breakdown.append({
            "factor": "Nausea",
            "points": 8,
            "severity": "low"
        })

    if _is_true(symptoms.get("vomiting")):
        score += 12
        breakdown.append({
            "factor": "Vomiting",
            "points": 12,
            "severity": "medium"
        })

    if _is_true(symptoms.get("diarrhea")):
        score += 12
        breakdown.append({
            "factor": "Diarrhea",
            "points": 12,
            "severity": "medium"
        })

    if _is_true(symptoms.get("muscle_pain")):
        score += 8
        breakdown.append({
            "factor": "Muscle pain",
            "points": 8,
            "severity": "low"
        })

    if _is_true(symptoms.get("fatigue")):
        score += 5
        breakdown.append({
            "factor": "Severe fatigue",
            "points": 5,
            "severity": "low"
        })

    # ========== 3. VITALS ASSESSMENT ==========

    # SpO2 (Oxygen Saturation)
    spo2 = _get_float(vitals.get("spo2_percentage"))
    if spo2 is not None:
        if spo2 < 90:
            score += 30
            breakdown.append({
                "factor": f"Critical SpO2 ({spo2}%)",
                "points": 30,
                "severity": "critical"
            })
        elif spo2 < 92:
            score += 20
            breakdown.append({
                "factor": f"Low SpO2 ({spo2}%)",
                "points": 20,
                "severity": "high"
            })

    # Temperature
    temp = _get_float(vitals.get("temperature_celsius"))
    if temp is not None:
        if temp >= 39.5:
            score += 25
            breakdown.append({
                "factor": f"Very high fever ({temp}°C)",
                "points": 25,
                "severity": "high"
            })
        elif temp > 38.5:
            score += 20
            breakdown.append({
                "factor": f"High fever ({temp}°C)",
                "points": 20,
                "severity": "medium"
            })
        elif temp > 37.5:
            score += 10
            breakdown.append({
                "factor": f"Elevated temperature ({temp}°C)",
                "points": 10,
                "severity": "low"
            })

    # Heart Rate
    heart_rate = _get_float(vitals.get("heart_rate_bpm"))
    if heart_rate is not None:
        if heart_rate > 120:
            score += 15
            breakdown.append({
                "factor": f"Tachycardia ({heart_rate} bpm)",
                "points": 15,
                "severity": "medium"
            })
        elif heart_rate < 50:
            score += 10
            breakdown.append({
                "factor": f"Bradycardia ({heart_rate} bpm)",
                "points": 10,
                "severity": "low"
            })

    # Blood Pressure
    systolic = _get_float(vitals.get("systolic_bp"))
    diastolic = _get_float(vitals.get("diastolic_bp"))
    if systolic is not None:
        if systolic > 180:
            score += 20
            breakdown.append({
                "factor": f"Hypertensive crisis (Systolic {systolic})",
                "points": 20,
                "severity": "high"
            })
        elif systolic < 90:
            score += 15
            breakdown.append({
                "factor": f"Hypotension (Systolic {systolic})",
                "points": 15,
                "severity": "medium"
            })

    # ========== 4. CRITICAL LAB MARKERS ==========

    # Platelet Count (low = risk of bleeding)
    platelets = _get_float(labs.get("platelet_count"))
    if platelets is not None:
        if platelets < 50000:
            score += 40
            breakdown.append({
                "factor": f"Severe thrombocytopenia (Platelets {platelets})",
                "points": 40,
                "severity": "critical"
            })
        elif platelets < 100000:
            score += 30
            breakdown.append({
                "factor": f"Low platelet count ({platelets})",
                "points": 30,
                "severity": "high"
            })

    # White Blood Cell Count
    wbc = _get_float(labs.get("wbc_count"))
    if wbc is not None:
        if wbc > 15000:
            score += 20
            breakdown.append({
                "factor": f"Severe leukocytosis (WBC {wbc})",
                "points": 20,
                "severity": "high"
            })
        elif wbc > 12000:
            score += 15
            breakdown.append({
                "factor": f"Elevated WBC count ({wbc})",
                "points": 15,
                "severity": "medium"
            })
        elif wbc < 4000:
            score += 15
            breakdown.append({
                "factor": f"Low WBC count ({wbc})",
                "points": 15,
                "severity": "medium"
            })

    # CRP (C-Reactive Protein - inflammation marker)
    crp = _get_float(labs.get("crp_inflammation"))
    if crp is not None:
        if crp > 100:
            score += 25
            breakdown.append({
                "factor": f"Severe inflammation (CRP {crp})",
                "points": 25,
                "severity": "high"
            })
        elif crp > 10:
            score += 15
            breakdown.append({
                "factor": f"High CRP ({crp})",
                "points": 15,
                "severity": "medium"
            })

    # ========== 5. UNDERLYING VULNERABILITIES ==========

    # +5 for ANY underlying health condition
    vuln_count = sum(1 for k, v in vulnerabilities.items() if _is_true(v))
    if vuln_count > 0:
        score += 5
        breakdown.append({
            "factor": f"Underlying health vulnerabilities ({vuln_count} conditions)",
            "points": 5,
            "severity": "low"
        })

    # ========== 6. CAP SCORE AND DETERMINE LEVEL ==========

    score = min(score, 100)  # Cap at 100

    # Determine risk level
    if score <= 25:
        risk_level = "LOW"
        color = "green"
    elif score <= 50:
        risk_level = "MODERATE"
        color = "amber"
    elif score <= 75:
        risk_level = "HIGH"
        color = "amber"
    else:
        risk_level = "CRITICAL"
        color = "red"

    # ========== 7. GENERATE RECOMMENDATIONS ==========

    if risk_level == "CRITICAL":
        recommendations.append("🚨 Immediate medical attention required")
        recommendations.append("Do NOT clear for travel without medical clearance")
        recommendations.append("Contact airport medical team immediately")
        recommendations.append("Isolate traveler pending evaluation")
    elif risk_level == "HIGH":
        recommendations.append("⚠️ Secondary health screening recommended")
        recommendations.append("Medical clearance required before travel")
        recommendations.append("Monitor vitals before boarding")
        recommendations.append("Notify destination checkpoint")
    elif risk_level == "MODERATE":
        recommendations.append("📋 Health advisory issued")
        recommendations.append("Self-monitoring recommended during travel")
        recommendations.append("Carry medications and medical documentation")
        recommendations.append("Report symptoms to crew if worsening")
    else:
        recommendations.append("✅ Cleared for travel")
        recommendations.append("No additional screening required")
        recommendations.append("Standard health precautions apply")

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "color": color,
        "breakdown": breakdown,
        "recommendations": recommendations,
        # Metadata for dashboard counts
        "conditions_found": vuln_count,
        "symptoms_found": sum(1 for k, v in symptoms.items() if _is_true(v)),
        "abnormal_labs_found": int(
            (platelets and platelets < 100000) or
            (wbc and (wbc > 12000 or wbc < 4000)) or
            (crp and crp > 10)
        ),
    }
