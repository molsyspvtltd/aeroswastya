"""
ICD-10 Compression Engine
Compresses clinical data into shorthand payload and expands back
"""
from typing import Dict, List, Optional
from app.core.security import sign_payload, verify_payload_signature
from fastapi import HTTPException, status


# Ebola-specific ICD-10 codes with severity weights
EBOLA_ICD10_CODES = {
    "A98.4": {"description": "Ebola virus disease", "weight": 10.0, "reportable": True},
    "R50.9": {"description": "Fever, unspecified", "weight": 3.0, "reportable": False},
    "R11.0": {"description": "Nausea", "weight": 1.5, "reportable": False},
    "R11.1": {"description": "Vomiting", "weight": 2.0, "reportable": False},
    "R19.7": {"description": "Diarrhea", "weight": 2.5, "reportable": False},
    "M79.1": {"description": "Myalgia (muscle pain)", "weight": 2.0, "reportable": False},
    "M25.50": {"description": "Joint pain", "weight": 1.5, "reportable": False},
    "R53.83": {"description": "Fatigue", "weight": 1.5, "reportable": False},
    "R51": {"description": "Headache", "weight": 1.5, "reportable": False},
    "R23.3": {"description": "Rash", "weight": 2.5, "reportable": False},
    "R58": {"description": "Hemorrhage", "weight": 8.0, "reportable": True},
    "R68.83": {"description": "Chills", "weight": 2.0, "reportable": False},
    "K92.1": {"description": "Blood in stool", "weight": 6.0, "reportable": True},
}


class ICD10Service:
    """
    ICD-10 compression and expansion service

    Payload Format (pipe-delimited):
    VERSION|PNR|UID|GEO|ICD|VITALS|SWAB|STATUS|SIG

    Example:
    1.0|ABC123|42|CP1|A98.4,R50.9|37.2,70,98|PENDING|GREEN|abc123def...
    """

    PAYLOAD_VERSION = "1.0"

    @staticmethod
    def compress(
        pnr: str,
        traveler_id: int,
        checkpoint_code: str,
        icd10_codes: List[str],
        vitals: Dict[str, float],
        swab_result: Optional[str],
        checkpoint_status: str
    ) -> str:
        """
        Compress clinical data into pipe-delimited payload

        Args:
            pnr: Passenger Name Record
            traveler_id: Unique traveler ID
            checkpoint_code: Checkpoint identifier (e.g., "CP1")
            icd10_codes: List of ICD-10 codes
            vitals: Dict with temp, hr, spo2
            swab_result: Lab test result
            checkpoint_status: GREEN/AMBER/RED

        Returns:
            Signed payload string
        """
        # Build payload sections
        version = ICD10Service.PAYLOAD_VERSION
        uid = str(traveler_id)
        geo = checkpoint_code
        icd = ",".join(icd10_codes) if icd10_codes else "NONE"

        # Vitals: temperature,heart_rate,spo2
        vitals_str = f"{vitals.get('temperature', 0)},{vitals.get('heart_rate', 0)},{vitals.get('spo2', 0)}"

        swab = swab_result or "PENDING"
        status = checkpoint_status

        # Build unsigned payload
        payload_parts = [version, pnr, uid, geo, icd, vitals_str, swab, status]
        payload = "|".join(payload_parts)

        # Sign payload
        signature = sign_payload(payload)

        # Append signature
        signed_payload = f"{payload}|{signature}"

        return signed_payload

    @staticmethod
    def expand(signed_payload: str) -> Dict:
        """
        Expand and verify signed payload

        Args:
            signed_payload: Pipe-delimited signed payload

        Returns:
            Dict with structured data

        Raises:
            HTTPException: If signature is invalid or format is wrong
        """
        parts = signed_payload.split("|")

        if len(parts) != 9:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid payload format: expected 9 parts, got {len(parts)}"
            )

        # Extract parts
        version, pnr, uid, geo, icd_str, vitals_str, swab, status_val, signature = parts

        # Verify signature
        payload_without_sig = "|".join(parts[:8])
        if not verify_payload_signature(payload_without_sig, signature):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Payload signature verification failed - data may be tampered"
            )

        # Parse ICD-10 codes
        icd10_codes = icd_str.split(",") if icd_str != "NONE" else []

        # Parse vitals
        vitals_parts = vitals_str.split(",")
        vitals = {
            "temperature": float(vitals_parts[0]) if len(vitals_parts) > 0 else None,
            "heart_rate": int(float(vitals_parts[1])) if len(vitals_parts) > 1 else None,
            "spo2": float(vitals_parts[2]) if len(vitals_parts) > 2 else None,
        }

        return {
            "version": version,
            "pnr": pnr,
            "traveler_id": int(uid),
            "checkpoint_code": geo,
            "icd10_codes": icd10_codes,
            "vitals": vitals,
            "swab_result": swab,
            "checkpoint_status": status_val,
            "signature_valid": True
        }

    @staticmethod
    def symptoms_to_icd10(symptoms: Dict[str, bool]) -> List[str]:
        """
        Convert symptom checklist to ICD-10 codes

        Args:
            symptoms: Dict like {"fever": True, "headache": False, ...}

        Returns:
            List of ICD-10 codes
        """
        # Symptom to ICD-10 mapping
        symptom_map = {
            "fever": "R50.9",
            "nausea": "R11.0",
            "vomiting": "R11.1",
            "diarrhea": "R19.7",
            "muscle_pain": "M79.1",
            "joint_pain": "M25.50",
            "fatigue": "R53.83",
            "headache": "R51",
            "rash": "R23.3",
            "bleeding": "R58",
            "chills": "R68.83",
            "bloody_stool": "K92.1",
        }

        icd10_codes = []
        for symptom, is_present in symptoms.items():
            if is_present and symptom in symptom_map:
                code = symptom_map[symptom]
                if code not in icd10_codes:
                    icd10_codes.append(code)

        return icd10_codes

    @staticmethod
    def calculate_severity_score(icd10_codes: List[str]) -> float:
        """
        Calculate severity score from ICD-10 codes

        Args:
            icd10_codes: List of ICD-10 codes

        Returns:
            Severity score (sum of weights)
        """
        total_weight = 0.0
        for code in icd10_codes:
            if code in EBOLA_ICD10_CODES:
                total_weight += EBOLA_ICD10_CODES[code]["weight"]

        return total_weight
