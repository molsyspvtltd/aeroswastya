"""
Pytest configuration and fixtures
Sets up test database and async test client
"""
import pytest
import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from httpx import AsyncClient, ASGITransport

from app.core.database import Base, get_db
from app.core.redis_client import get_redis
from app.main import app
from app.models.db_models import User, Checkpoint, UserRole
from app.core.security import create_access_token

# Test database URL (SQLite in-memory for speed)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


# ============== ASYNC EVENT LOOP ==============

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ============== TEST DATABASE ==============

@pytest.fixture(scope="function")
async def test_db():
    """Create test database for each test"""
    # Create async engine
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=NullPool,
    )

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session factory
    TestingSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with TestingSessionLocal() as session:
        yield session

    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


# ============== MOCK REDIS ==============

class MockRedis:
    """Mock Redis client for testing"""
    def __init__(self):
        self.data = {}

    async def get(self, key):
        return self.data.get(key)

    async def setex(self, key, seconds, value):
        self.data[key] = value

    async def delete(self, key):
        if key in self.data:
            del self.data[key]

    async def exists(self, key):
        return key in self.data

    async def ping(self):
        return True


@pytest.fixture
def mock_redis():
    """Provide mock Redis client"""
    return MockRedis()


# ============== TEST CLIENT ==============

@pytest.fixture
async def client(test_db: AsyncSession, mock_redis: MockRedis) -> AsyncGenerator[AsyncClient, None]:
    """Create test HTTP client with database override"""

    # Override dependencies
    async def override_get_db():
        yield test_db

    async def override_get_redis():
        return mock_redis

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis

    # Create client
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    # Clear overrides
    app.dependency_overrides.clear()


# ============== TEST DATA FIXTURES ==============

@pytest.fixture
async def test_checkpoint(test_db: AsyncSession):
    """Create test checkpoint"""
    checkpoint = Checkpoint(
        code="CP1",
        name="Test Airport (Nairobi)",
        country="Kenya",
        city="Nairobi",
        latitude=-1.3192,
        longitude=36.9275,
        timezone="Africa/Nairobi"
    )
    test_db.add(checkpoint)
    await test_db.commit()
    await test_db.refresh(checkpoint)
    return checkpoint


@pytest.fixture
async def test_traveler(test_db: AsyncSession):
    """Create test traveler user"""
    traveler = User(
        phone="+254712345678",
        full_name="John Doe",
        role=UserRole.TRAVELER,
        email="john@example.com",
        passport_number="AB123456",
        nationality="Kenyan"
    )
    test_db.add(traveler)
    await test_db.commit()
    await test_db.refresh(traveler)
    return traveler


@pytest.fixture
async def test_agent(test_db: AsyncSession, test_checkpoint: Checkpoint):
    """Create test agent user"""
    agent = User(
        phone="+254712345679",
        full_name="Agent Smith",
        role=UserRole.AGENT,
        email="agent@example.com",
        checkpoint_id=test_checkpoint.id
    )
    test_db.add(agent)
    await test_db.commit()
    await test_db.refresh(agent)
    return agent


@pytest.fixture
def traveler_token(test_traveler: User):
    """Generate JWT token for test traveler"""
    return create_access_token({
        "sub": str(test_traveler.id),
        "phone": test_traveler.phone,
        "role": test_traveler.role.value
    })


@pytest.fixture
def agent_token(test_agent: User):
    """Generate JWT token for test agent"""
    return create_access_token({
        "sub": str(test_agent.id),
        "phone": test_agent.phone,
        "role": test_agent.role.value
    })
