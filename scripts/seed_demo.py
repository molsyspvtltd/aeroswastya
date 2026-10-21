"""
Demo Seed Data Script
Populates database with 4 demo travelers + 3 agents for scenarios A-D
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import settings
from app.core.database import Base
from app.models.db_models import User, Checkpoint, UserRole
from datetime import datetime


async def seed_demo_data():
    """Seed demo data for scenarios"""

    print("🌱 Seeding demo data...")

    # Create engine
    engine = create_async_engine(settings.DATABASE_URL, echo=True)

    # Create session
    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with AsyncSessionLocal() as session:

        # ============== CHECKPOINTS ==============
        print("📍 Creating checkpoints...")

        checkpoints = [
            Checkpoint(
                code="CP1",
                name="Jomo Kenyatta International Airport (Nairobi)",
                country="Kenya",
                city="Nairobi",
                latitude=-1.3192,
                longitude=36.9275,
                timezone="Africa/Nairobi"
            ),
            Checkpoint(
                code="CP2",
                name="Dubai International Airport (Dubai)",
                country="UAE",
                city="Dubai",
                latitude=25.2532,
                longitude=55.3657,
                timezone="Asia/Dubai"
            ),
            Checkpoint(
                code="CP3",
                name="Kempegowda International Airport (Bangalore)",
                country="India",
                city="Bangalore",
                latitude=13.1986,
                longitude=77.7066,
                timezone="Asia/Kolkata"
            )
        ]

        for cp in checkpoints:
            session.add(cp)

        await session.commit()

        # Refresh to get IDs
        for cp in checkpoints:
            await session.refresh(cp)

        print(f"✅ Created {len(checkpoints)} checkpoints")

        # ============== AGENTS ==============
        print("👮 Creating agents...")

        agents = [
            User(
                phone="+254700001001",
                full_name="Alice Mwangi",
                role=UserRole.AGENT,
                email="alice.agent@aeroshield.gov",
                checkpoint_id=checkpoints[0].id  # CP1 - Nairobi
            ),
            User(
                phone="+971500001002",
                full_name="Hassan Al-Farsi",
                role=UserRole.AGENT,
                email="hassan.agent@aeroshield.gov",
                checkpoint_id=checkpoints[1].id  # CP2 - Dubai
            ),
            User(
                phone="+919800001003",
                full_name="Priya Sharma",
                role=UserRole.AGENT,
                email="priya.agent@aeroshield.gov",
                checkpoint_id=checkpoints[2].id  # CP3 - Bangalore
            )
        ]

        for agent in agents:
            session.add(agent)

        await session.commit()
        print(f"✅ Created {len(agents)} agents")

        # ============== TRAVELERS (DEMO SCENARIOS) ==============
        print("✈️ Creating demo travelers...")

        travelers = [
            # Scenario A: Healthy Traveler
            User(
                phone="+254712000001",
                full_name="Sarah Johnson",
                role=UserRole.TRAVELER,
                email="sarah.traveler@example.com",
                passport_number="US123456789",
                nationality="American"
            ),

            # Scenario B: Ebola Case (Detected at CP2)
            User(
                phone="+254712000002",
                full_name="David Kimani",
                role=UserRole.TRAVELER,
                email="david.traveler@example.com",
                passport_number="KE987654321",
                nationality="Kenyan"
            ),

            # Scenario C: Dengue False Positive
            User(
                phone="+971500002003",
                full_name="Fatima Al-Noor",
                role=UserRole.TRAVELER,
                email="fatima.traveler@example.com",
                passport_number="AE456789123",
                nationality="Emirati"
            ),

            # Scenario D: Recovered Patient
            User(
                phone="+919800002004",
                full_name="Ravi Kumar",
                role=UserRole.TRAVELER,
                email="ravi.traveler@example.com",
                passport_number="IN321654987",
                nationality="Indian"
            )
        ]

        for traveler in travelers:
            session.add(traveler)

        await session.commit()
        print(f"✅ Created {len(travelers)} demo travelers")

        # ============== ADMIN USER ==============
        print("👑 Creating admin user...")

        admin = User(
            phone="+919800000000",
            full_name="System Administrator",
            role=UserRole.ADMIN,
            email="admin@aeroshield.gov"
        )

        session.add(admin)
        await session.commit()
        print("✅ Created admin user")

        # ============== SUMMARY ==============
        print("\n" + "="*60)
        print("🎉 DEMO DATA SEEDED SUCCESSFULLY!")
        print("="*60)
        print("\n📋 CREDENTIALS FOR TESTING:\n")

        print("🔹 TRAVELERS:")
        for i, t in enumerate(travelers, 1):
            print(f"   Scenario {chr(64+i)}: {t.full_name}")
            print(f"   Phone: {t.phone}")
            print(f"   PNR: DEMO{i:03d}\n")

        print("🔹 AGENTS:")
        for agent, cp in zip(agents, checkpoints):
            print(f"   {agent.full_name} @ {cp.name}")
            print(f"   Phone: {agent.phone}\n")

        print("🔹 ADMIN:")
        print(f"   {admin.full_name}")
        print(f"   Phone: {admin.phone}\n")

        print("="*60)
        print("ℹ️  Use /api/v1/auth/otp/send to get OTP for any phone")
        print("ℹ️  In DEBUG mode, OTP will be printed to console")
        print("="*60 + "\n")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_demo_data())
