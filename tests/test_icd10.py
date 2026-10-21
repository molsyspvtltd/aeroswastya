"""
ICD-10 Compression Tests
Tests payload compression, expansion, and signature verification
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_compress_expand_roundtrip(client: AsyncClient, agent_token):
    """Test compress -> expand roundtrip with signature verification"""

    # Compress
    compress_response = await client.post(
        "/api/v1/icd10/compress",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={
            "pnr": "TEST123",
            "traveler_id": 42,
            "checkpoint_code": "CP1",
            "icd10_codes": ["R50.9", "R11.0"],
            "vitals": {
                "temperature": 37.5,
                "heart_rate": 85,
                "spo2": 97
            },
            "swab_result": "PENDING",
            "checkpoint_status": "GREEN"
        }
    )

    assert compress_response.status_code == 200
    compress_data = compress_response.json()
    payload = compress_data["payload"]
    assert "|" in payload  # Pipe-delimited
    assert len(payload.split("|")) == 9  # 8 fields + signature

    # Expand
    expand_response = await client.post(
        "/api/v1/icd10/expand",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={"payload": payload}
    )

    assert expand_response.status_code == 200
    expand_data = expand_response.json()
    assert expand_data["pnr"] == "TEST123"
    assert expand_data["traveler_id"] == 42
    assert expand_data["checkpoint_code"] == "CP1"
    assert "R50.9" in expand_data["icd10_codes"]
    assert expand_data["signature_valid"] is True


@pytest.mark.asyncio
async def test_expand_tampered_payload(client: AsyncClient, agent_token):
    """Test expansion fails with tampered payload"""

    # Valid payload
    compress_response = await client.post(
        "/api/v1/icd10/compress",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={
            "pnr": "TEST123",
            "traveler_id": 42,
            "checkpoint_code": "CP1",
            "icd10_codes": ["R50.9"],
            "vitals": {"temperature": 37.5, "heart_rate": 85, "spo2": 97},
            "swab_result": "PENDING",
            "checkpoint_status": "GREEN"
        }
    )

    payload = compress_response.json()["payload"]

    # Tamper with payload (change temperature)
    tampered_payload = payload.replace("37.5", "40.0")

    # Expand tampered payload
    expand_response = await client.post(
        "/api/v1/icd10/expand",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={"payload": tampered_payload}
    )

    assert expand_response.status_code == 401  # Signature verification failed


@pytest.mark.asyncio
async def test_symptoms_to_icd10(client: AsyncClient, agent_token):
    """Test symptom-to-ICD10 code mapping"""

    response = await client.post(
        "/api/v1/icd10/symptoms-to-codes",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={
            "symptoms": {
                "fever": True,
                "headache": True,
                "vomiting": False,
                "bleeding": True
            }
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "R50.9" in data["icd10_codes"]  # Fever
    assert "R51" in data["icd10_codes"]  # Headache
    assert "R58" in data["icd10_codes"]  # Bleeding
    assert "R11.1" not in data["icd10_codes"]  # Vomiting (False)
    assert data["count"] == 3
    assert data["severity_score"] > 0


@pytest.mark.asyncio
async def test_ebola_code_high_severity(client: AsyncClient, agent_token):
    """Test that Ebola code (A98.4) has high severity score"""

    response = await client.post(
        "/api/v1/icd10/symptoms-to-codes",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={
            "symptoms": {
                "fever": True,
                "bleeding": True
            }
        }
    )

    data = response.json()
    severity_without_ebola = data["severity_score"]

    # Note: A98.4 (Ebola) is not auto-mapped from symptoms
    # It requires explicit clinical diagnosis
    # But we can verify the code exists in our mapping
    from app.services.icd10_service import EBOLA_ICD10_CODES
    assert "A98.4" in EBOLA_ICD10_CODES
    assert EBOLA_ICD10_CODES["A98.4"]["weight"] == 10.0  # Highest severity
