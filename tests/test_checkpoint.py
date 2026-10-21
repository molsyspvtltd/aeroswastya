"""
Checkpoint Tests
Tests core checkpoint orchestration flow
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_checkpoint_submit_healthy(client: AsyncClient, test_traveler, test_checkpoint, agent_token):
    """Test checkpoint submission with healthy vitals"""

    response = await client.post(
        "/api/v1/checkpoint/submit",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={
            "traveler_id": test_traveler.id,
            "checkpoint_id": test_checkpoint.id,
            "pnr": "TEST001",
            "temperature": 36.8,
            "weight": 70.5,
            "blood_pressure_systolic": 120,
            "blood_pressure_diastolic": 80,
            "heart_rate": 72,
            "oxygen_saturation": 98.0,
            "symptoms": {
                "fever": False,
                "nausea": False,
                "vomiting": False,
                "diarrhea": False,
                "muscle_pain": False,
                "joint_pain": False,
                "fatigue": False,
                "headache": False,
                "rash": False,
                "bleeding": False,
                "chills": False,
                "bloody_stool": False
            },
            "swab_test_result": "NEGATIVE",
            "notes": "Routine screening"
        }
    )

    assert response.status_code == 201
    data = response.json()

    # Should be GREEN (healthy)
    assert data["checkpoint_status"] == "GREEN"
    assert data["risk_assessment"]["risk_level"] == "LOW"
    assert data["alert_triggered"] is False
    assert data["case_created"] is None
    assert "health_record_id" in data
    assert "icd10_payload" in data


@pytest.mark.asyncio
async def test_checkpoint_submit_positive_swab_triggers_red(
    client: AsyncClient,
    test_traveler,
    test_checkpoint,
    agent_token
):
    """Test that POSITIVE swab result forces RED status and creates case"""

    response = await client.post(
        "/api/v1/checkpoint/submit",
        headers={"Authorization": f"Bearer {agent_token}"},
        json={
            "traveler_id": test_traveler.id,
            "checkpoint_id": test_checkpoint.id,
            "pnr": "TEST002",
            "temperature": 37.2,  # Normal temp
            "heart_rate": 75,
            "oxygen_saturation": 97.0,
            "symptoms": {
                "fever": False,
                "nausea": False,
                "vomiting": False,
                "diarrhea": False,
                "muscle_pain": False,
                "joint_pain": False,
                "fatigue": False,
                "headache": False,
                "rash": False,
                "bleeding": False,
                "chills": False,
                "bloody_stool": False
            },
            "swab_test_result": "POSITIVE",  # Positive swab
            "notes": "Swab test positive"
        }
    )

    assert response.status_code == 201
    data = response.json()

    # POSITIVE swab should force RED status
    assert data["checkpoint_status"] == "RED"
    assert data["alert_triggered"] is True
    assert data["case_created"] is not None  # Case should be auto-created
    assert data["risk_assessment"]["risk_level"] in ["MEDIUM", "HIGH"]
