"""
Redis client for async operations
Handles OTP storage, sessions, rate limiting, and caching
"""
import redis.asyncio as redis
from app.core.config import settings
from typing import Optional


class RedisClient:
    """Async Redis client wrapper"""

    def __init__(self):
        self.redis: Optional[redis.Redis] = None

    async def connect(self):
        """Initialize Redis connection"""
        self.redis = await redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=50,
        )
        return self.redis

    async def disconnect(self):
        """Close Redis connection"""
        if self.redis:
            await self.redis.close()

    async def get_client(self) -> redis.Redis:
        """Get Redis client instance"""
        if not self.redis:
            await self.connect()
        return self.redis


# Global Redis client instance
redis_client = RedisClient()


class RedisKeys:
    """Redis key patterns for consistent naming"""

    @staticmethod
    def otp(phone: str) -> str:
        """OTP key pattern: otp:{phone}"""
        return f"otp:{phone}"

    @staticmethod
    def session(user_id: int) -> str:
        """Session key pattern: session:{user_id}"""
        return f"session:{user_id}"

    @staticmethod
    def wearable_live(traveler_id: int) -> str:
        """Live wearable data: wearable:live:{traveler_id}"""
        return f"wearable:live:{traveler_id}"

    @staticmethod
    def alert_queue(checkpoint_id: int) -> str:
        """Alert queue: alerts:checkpoint:{checkpoint_id}"""
        return f"alerts:checkpoint:{checkpoint_id}"

    @staticmethod
    def rate_limit(identifier: str) -> str:
        """Rate limit counter: ratelimit:{identifier}"""
        return f"ratelimit:{identifier}"

    @staticmethod
    def steg_temp_key(traveler_id: int, pnr: str) -> str:
        """Temporary steg encryption key: steg:tempkey:{traveler_id}:{pnr}"""
        return f"steg:tempkey:{traveler_id}:{pnr}"

    @staticmethod
    def refresh_token(jti: str) -> str:
        """Refresh token tracking: refresh:{jti}"""
        return f"refresh:{jti}"


async def get_redis() -> redis.Redis:
    """
    Dependency for getting Redis client
    Usage: redis_conn = Depends(get_redis)
    """
    return await redis_client.get_client()
