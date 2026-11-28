"""Redis: reyting, rate-limit va WebSocket voqealari.

Redis mavjud bo'lmaganda (masalan, Docker'siz mahalliy ishda) xotira
(reyting va voqealar faqat shu jarayon ichida saqlanadi) ishlatiladi.
"""

import asyncio
import json
import logging
import time
from collections.abc import AsyncGenerator, AsyncIterator

import redis.asyncio as aioredis

from app.config import settings

logger = logging.getLogger("tycoon.redis")

LEADERBOARD_KEY = "tycoon:leaderboard"
EVENTS_CHANNEL = "tycoon:events"

redis_client = aioredis.Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True,
    health_check_interval=30,
)


class MemoryPubSub:
    """Redis pub/sub o'rniga ishlaydigan oddiy xotira obunasi."""

    def __init__(self, owner: "MemoryRedis") -> None:
        self.owner = owner
        self.queue: asyncio.Queue[str] = asyncio.Queue()
        self.channel: str | None = None

    async def subscribe(self, channel: str) -> None:
        self.channel = channel
        self.owner.subscribers.setdefault(channel, []).append(self.queue)

    def listen(self) -> AsyncIterator[dict]:
        async def iterator() -> AsyncGenerator[dict, None]:
            while True:
                data = await self.queue.get()
                yield {"type": "message", "data": data}

        return iterator()

    async def close(self) -> None:
        if self.channel:
            queues = self.owner.subscribers.get(self.channel, [])
            if self.queue in queues:
                queues.remove(self.queue)


class MemoryRedis:
    """Redis bo'lmaganda ishlatiladigan minimal xotira amallari."""

    def __init__(self) -> None:
        self.scores: dict[str, float] = {}
        self.flags: dict[str, float] = {}
        self.subscribers: dict[str, list[asyncio.Queue[str]]] = {}

    async def zadd(self, key: str, mapping: dict[str, float]) -> None:
        self.scores.update({str(member): float(score) for member, score in mapping.items()})

    async def zrevrange(self, key: str, start: int, end: int, withscores: bool = False):
        ordered = sorted(self.scores.items(), key=lambda item: (-item[1], item[0]))
        selected = ordered[start : end + 1 if end >= 0 else len(ordered)]
        if withscores:
            return [(member, score) for member, score in selected]
        return [member for member, _ in selected]

    async def zrevrank(self, key: str, member: str) -> int | None:
        ordered = sorted(self.scores.items(), key=lambda item: (-item[1], item[0]))
        for index, (name, _) in enumerate(ordered):
            if name == str(member):
                return index
        return None

    async def set(self, key: str, value: str, nx: bool = False, ex: int | None = None):
        now = time.monotonic()
        if nx and key in self.flags and self.flags[key] > now:
            return None
        self.flags[key] = now + (ex or 0)
        return True

    async def publish(self, channel: str, message: str) -> None:
        for queue in list(self.subscribers.get(channel, [])):
            queue.put_nowait(message)

    def pubsub(self) -> MemoryPubSub:
        return MemoryPubSub(self)

    async def aclose(self) -> None:
        self.subscribers.clear()


_client: aioredis.Redis | MemoryRedis | None = None
_client_lock = asyncio.Lock()


async def get_client() -> aioredis.Redis | MemoryRedis:
    """Redisga ulanishni sinab ko'radi; bo'lmasa xotira rejimiga o'tadi."""
    global _client
    if _client is None:
        async with _client_lock:
            if _client is None:
                try:
                    await asyncio.wait_for(redis_client.ping(), timeout=1.5)
                    _client = redis_client
                except Exception as error:
                    logger.warning("Redis mavjud emas (%s) — xotira rejimi ishlatiladi", type(error).__name__)
                    _client = MemoryRedis()
    return _client


async def get_redis() -> AsyncGenerator[aioredis.Redis | MemoryRedis, None]:
    """FastAPI dependency sifatida ham ishlatilishi mumkin."""
    yield await get_client()


async def close_redis() -> None:
    client = await get_client()
    await client.aclose()


async def update_score(telegram_id: int, balance: float) -> None:
    client = await get_client()
    await client.zadd(LEADERBOARD_KEY, {str(telegram_id): balance})


async def top_scores(limit: int = 10) -> list[tuple[str, float]]:
    client = await get_client()
    return await client.zrevrange(LEADERBOARD_KEY, 0, limit - 1, withscores=True)


async def player_rank(telegram_id: int) -> int | None:
    client = await get_client()
    rank = await client.zrevrank(LEADERBOARD_KEY, str(telegram_id))
    return None if rank is None else int(rank) + 1


async def check_rate_limit(key: str, seconds: int) -> bool:
    """Agar so'rov ruxsat etilsa True qaytaradi (Redis SET NX EX)."""
    client = await get_client()
    created = await client.set(key, "1", nx=True, ex=seconds)
    return bool(created)


async def publish_event(payload: dict) -> None:
    """Barcha backend worker'laridagi WebSocket mijozlariga tarqatish."""
    client = await get_client()
    await client.publish(
        EVENTS_CHANNEL,
        json.dumps(payload, ensure_ascii=False, default=str),
    )
