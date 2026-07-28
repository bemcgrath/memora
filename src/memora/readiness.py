from typing import Protocol

from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


class ReadinessChecker(Protocol):
    async def check(self) -> dict[str, str]: ...


class InfrastructureReadinessChecker:
    def __init__(self, engine: AsyncEngine, redis: Redis) -> None:
        self._engine = engine
        self._redis = redis

    async def check(self) -> dict[str, str]:
        async with self._engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        await self._redis.ping()
        return {"database": "ready", "redis": "ready"}
