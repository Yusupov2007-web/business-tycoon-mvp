"""Redis: reyting, rate-limit va WebSocket voqealari uchun."""

import json
from collections.abc import AsyncGenerator

import redis.asyncio as aioredis

from app.config import settings

LEADERBOARD_KEY = "tycoon:leaderboard"
EVENTS_CHANNEL = "tycoon:events"

redis_client = aioredis.Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True,
    health_check_interval=30,
)


async def get_redis() -> AsyncGenerator[aioredis.Redis, None]:
    """FastAPI dependency sifatida ham ishlatilishi mumkin."""
    yield redis_client


async def close_redis() -> None:
    await redis_client.aclose()


async def update_score(telegram_id: int, balance: float) -> None:
    await redis_client.zadd(LEADERBOARD_KEY, {str(telegram_id): balance})


async def top_scores(limit: int = 10) -> list[tuple[str, float]]:
    return await redis_client.zrevrange(LEADERBOARD_KEY, 0, limit - 1, withscores=True)


async def player_rank(telegram_id: int) -> int | None:
    rank = await redis_client.zrevrank(LEADERBOARD_KEY, str(telegram_id))
    return None if rank is None else int(rank) + 1


async def check_rate_limit(key: str, seconds: int) -> bool:
    """Agar so'rov ruxsat etilsa True qaytaradi (Redis SET NX EX)."""
    created = await redis_client.set(key, "1", nx=True, ex=seconds)
    return bool(created)


async def publish_event(payload: dict) -> None:
    """Barcha backend worker'laridagi WebSocket mijozlariga tarqatish."""
    await redis_client.publish(
        EVENTS_CHANNEL,
        json.dumps(payload, ensure_ascii=False, default=str),
    )
