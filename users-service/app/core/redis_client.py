import redis.asyncio as redis 
from app.core.config import settings

class RedisManager:

    def __init__(self):
        self.redis_client: redis.Redis | None = None

    async def connect_redis(self):
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding = "utf-8",
            decode_responses=True
        )

        await self.redis_client.ping()

    async def disconnect_redis(self):
        if self.redis_client:
            await self.redis_client.close()
            self.redis_client = None

redis_manager = RedisManager()

def get_redis_client() -> redis.Redis:
    if not redis_manager.redis_client:
        raise RuntimeError("Redis client is not connected. Ensure connect_redis() is called during app startup.")
    return redis_manager.redis_client