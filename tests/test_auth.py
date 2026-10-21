"""
Authentication Tests
Tests user registration, OTP flow, and token management
"""
import pytest
from httpx import AsyncClient
from app.models.db_models import UserRole


@pytest.mark.asyncio
async def test_register_traveler(client: AsyncClient):
    """Test traveler registration"""
    response = await client.post("/api/v1/auth/register", json={
        "phone": "+254700000001",
        "full_name": "Test Traveler",
        "role": "TRAVELER",
        "email": "traveler@test.com",
        "passport_number": "TEST001",
        "nationality": "Kenyan"
    })

    assert response.status_code == 201
    data = response.json()
    assert data["phone"] == "+254700000001"
    assert data["role"] == "TRAVELER"
    assert "user_id" in data


@pytest.mark.asyncio
async def test_register_agent(client: AsyncClient, test_checkpoint):
    """Test agent registration with checkpoint"""
    response = await client.post("/api/v1/auth/register", json={
        "phone": "+254700000002",
        "full_name": "Test Agent",
        "role": "AGENT",
        "checkpoint_id": test_checkpoint.id
    })

    assert response.status_code == 201
    data = response.json()
    assert data["role"] == "AGENT"


@pytest.mark.asyncio
async def test_register_duplicate_phone(client: AsyncClient, test_traveler):
    """Test registration with duplicate phone number"""
    response = await client.post("/api/v1/auth/register", json={
        "phone": test_traveler.phone,
        "full_name": "Duplicate User",
        "role": "TRAVELER"
    })

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_register_invalid_phone_format(client: AsyncClient):
    """Test registration with invalid phone format"""
    response = await client.post("/api/v1/auth/register", json={
        "phone": "1234567890",  # Missing country code
        "full_name": "Invalid Phone",
        "role": "TRAVELER"
    })

    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, test_traveler, traveler_token):
    """Test getting current user info"""
    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {traveler_token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_traveler.id
    assert data["phone"] == test_traveler.phone
    assert data["role"] == "TRAVELER"
