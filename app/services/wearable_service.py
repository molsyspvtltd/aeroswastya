"""
Wearable Simulation Service
Generates realistic simulated vitals for demo scenarios
"""
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
from app.models.db_models import WearableReading
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.redis_client import RedisKeys
import redis.asyncio as redis
import json


class WearableSimulator:
    """
    Generates realistic wearable data for different health profiles

    Profiles:
    - HEALTHY: Normal vitals
    - FEVER_DEVELOPING: Gradual temperature increase
    - CRITICAL: Severe symptoms
    - EBOLA_SCENARIO_B: Simulates Scenario B from project spec
    """

    PROFILES = {
        "HEALTHY": {
            "heart_rate": {"mean": 72, "std": 8, "min": 60, "max": 90},
            "temperature": {"mean": 36.6, "std": 0.2, "min": 36.0, "max": 37.2},
            "spo2": {"mean": 98, "std": 1, "min": 95, "max": 100},
            "steps": {"mean": 5000, "std": 2000}
        },
        "FEVER_DEVELOPING": {
            "heart_rate": {"mean": 92, "std": 12, "min": 75, "max": 115},
            "temperature": {"mean": 37.8, "std": 0.5, "min": 37.0, "max": 39.0},
            "spo2": {"mean": 96, "std": 2, "min": 93, "max": 99},
            "steps": {"mean": 2000, "std": 1000}
        },
        "CRITICAL": {
            "heart_rate": {"mean": 115, "std": 15, "min": 95, "max": 140},
            "temperature": {"mean": 39.5, "std": 0.8, "min": 38.5, "max": 41.0},
            "spo2": {"mean": 90, "std": 3, "min": 85, "max": 94},
            "steps": {"mean": 500, "std": 300}
        },
        "EBOLA_SCENARIO_B": {
            "heart_rate": {"mean": 105, "std": 15, "min": 85, "max": 130},
            "temperature": {"mean": 38.9, "std": 0.6, "min": 37.5, "max": 40.0},
            "spo2": {"mean": 92, "std": 3, "min": 88, "max": 96},
            "steps": {"mean": 1000, "std": 500}
        }
    }

    @staticmethod
    def generate_reading(profile: str = "HEALTHY", trend_modifier: float = 0.0) -> Dict:
        """
        Generate a single wearable reading

        Args:
            profile: Health profile name
            trend_modifier: -1.0 to 1.0 (adjusts severity)

        Returns:
            Dict with vitals
        """
        if profile not in WearableSimulator.PROFILES:
            profile = "HEALTHY"

        p = WearableSimulator.PROFILES[profile]

        # Generate with normal distribution
        heart_rate = int(np.clip(
            np.random.normal(p["heart_rate"]["mean"] + trend_modifier * 10, p["heart_rate"]["std"]),
            p["heart_rate"]["min"],
            p["heart_rate"]["max"]
        ))

        temperature = float(np.clip(
            np.random.normal(p["temperature"]["mean"] + trend_modifier * 0.5, p["temperature"]["std"]),
            p["temperature"]["min"],
            p["temperature"]["max"]
        ))

        spo2 = float(np.clip(
            np.random.normal(p["spo2"]["mean"] - trend_modifier * 2, p["spo2"]["std"]),
            p["spo2"]["min"],
            p["spo2"]["max"]
        ))

        steps = int(max(0, np.random.normal(p["steps"]["mean"], p["steps"]["std"])))

        return {
            "heart_rate": heart_rate,
            "temperature": round(temperature, 1),
            "spo2": round(spo2, 1),
            "steps": steps,
            "timestamp": datetime.utcnow().isoformat()
        }

    @staticmethod
    def generate_time_series(
        profile: str,
        hours: int = 24,
        interval_minutes: int = 30
    ) -> List[Dict]:
        """
        Generate time-series wearable data

        Args:
            profile: Health profile
            hours: Number of hours to generate
            interval_minutes: Reading interval

        Returns:
            List of readings with timestamps
        """
        readings = []
        num_readings = (hours * 60) // interval_minutes
        base_time = datetime.utcnow() - timedelta(hours=hours)

        for i in range(num_readings):
            # Add gradual trend (for FEVER_DEVELOPING)
            trend = 0.0
            if profile == "FEVER_DEVELOPING":
                trend = (i / num_readings) * 0.8  # Gradual worsening

            reading = WearableSimulator.generate_reading(profile, trend)
            reading["timestamp"] = (base_time + timedelta(minutes=i * interval_minutes)).isoformat()
            readings.append(reading)

        return readings


class WearableService:
    """Wearable data management service"""

    def __init__(self, db: AsyncSession, redis_conn: redis.Redis):
        self.db = db
        self.redis = redis_conn
        self.simulator = WearableSimulator()

    async def get_live_reading(self, traveler_id: int, profile: str = "HEALTHY") -> Dict:
        """
        Get live simulated reading (cached in Redis for 30 seconds)

        Args:
            traveler_id: Traveler ID
            profile: Health profile

        Returns:
            Live reading dict
        """
        cache_key = RedisKeys.wearable_live(traveler_id)

        # Check cache
        cached = await self.redis.get(cache_key)
        if cached:
            return json.loads(cached)

        # Generate new reading
        reading = self.simulator.generate_reading(profile)
        reading["traveler_id"] = traveler_id
        reading["profile"] = profile

        # Cache for 30 seconds
        await self.redis.setex(cache_key, 30, json.dumps(reading))

        return reading

    async def sync_readings(
        self,
        traveler_id: int,
        readings: List[Dict]
    ) -> int:
        """
        Sync wearable readings to database

        Args:
            traveler_id: Traveler ID
            readings: List of reading dicts

        Returns:
            Number of readings synced
        """
        for reading_data in readings:
            reading = WearableReading(
                traveler_id=traveler_id,
                heart_rate=reading_data["heart_rate"],
                temperature=reading_data["temperature"],
                spo2=reading_data["spo2"],
                steps=reading_data.get("steps", 0),
                device_id=reading_data.get("device_id"),
                reading_timestamp=datetime.fromisoformat(reading_data["timestamp"])
            )
            self.db.add(reading)

        await self.db.commit()

        return len(readings)

    async def get_history(
        self,
        traveler_id: int,
        hours: int = 24
    ) -> List[Dict]:
        """
        Get historical wearable readings from database

        Args:
            traveler_id: Traveler ID
            hours: Number of hours to fetch

        Returns:
            List of readings
        """
        from sqlalchemy import select
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)

        result = await self.db.execute(
            select(WearableReading)
            .where(
                WearableReading.traveler_id == traveler_id,
                WearableReading.reading_timestamp >= cutoff_time
            )
            .order_by(WearableReading.reading_timestamp.asc())
        )

        readings = result.scalars().all()

        return [
            {
                "heart_rate": r.heart_rate,
                "temperature": r.temperature,
                "spo2": r.spo2,
                "steps": r.steps,
                "timestamp": r.reading_timestamp.isoformat()
            }
            for r in readings
        ]
