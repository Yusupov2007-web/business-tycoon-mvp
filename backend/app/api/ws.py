"""WebSocket: real vaqtda o'yin holati va iqtisodiy voqealar."""

import asyncio
import json
from collections import defaultdict

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

from app.auth import identity_from_query
from app.database import SessionLocal
from app.redis_client import EVENTS_CHANNEL, get_client
from app.services.player import get_or_create_user

router = APIRouter()


class ConnectionManager:
    """Faol WebSocket ulanishlarini boshqaradi."""

    def __init__(self) -> None:
        self.active: dict[WebSocket, int] = {}
        self.by_user: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, websocket: WebSocket, user_id: int) -> None:
        await websocket.accept()
        self.active[websocket] = user_id
        self.by_user[user_id].add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        user_id = self.active.pop(websocket, None)
        if user_id is not None:
            self.by_user[user_id].discard(websocket)
            if not self.by_user[user_id]:
                self.by_user.pop(user_id, None)

    async def broadcast(self, payload: dict) -> None:
        dead: list[WebSocket] = []
        for websocket in list(self.active):
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_json(payload)
            except Exception:
                dead.append(websocket)
        for websocket in dead:
            self.disconnect(websocket)

    async def send_to_user(self, user_id: int, payload: dict) -> None:
        for websocket in list(self.by_user.get(user_id, set())):
            try:
                await websocket.send_json(payload)
            except Exception:
                self.disconnect(websocket)


manager = ConnectionManager()


@router.websocket("/ws/game")
async def game_socket(
    websocket: WebSocket,
    init_data: str | None = Query(default=None, alias="init_data"),
    dev_user_id: int | None = Query(default=None, alias="dev_user_id"),
) -> None:
    try:
        identity = identity_from_query(init_data, dev_user_id)
    except Exception as error:
        await websocket.close(code=4401, reason=str(getattr(error, "detail", "Avtorizatsiya xatosi")))
        return

    async with SessionLocal() as session:
        user = await get_or_create_user(session, identity)

    await manager.connect(websocket, user.telegram_id)
    await manager.send_to_user(
        user.telegram_id,
        {
            "type": "connected",
            "user_id": user.telegram_id,
            "message": "Business Tycoon bilan aloqa o'rnatildi",
        },
    )

    try:
        while True:
            message = await websocket.receive_text()
            if message == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(websocket)


async def redis_event_listener() -> None:
    """Redis pub/sub orqali barcha instance'lardan voqealarni qabul qiladi."""
    pubsub = (await get_client()).pubsub()
    await pubsub.subscribe(EVENTS_CHANNEL)
    try:
        async for message in pubsub.listen():
            if message.get("type") != "message":
                continue
            try:
                payload = json.loads(message["data"])
            except (TypeError, ValueError):
                continue
            await manager.broadcast(payload)
    except asyncio.CancelledError:
        pass
    finally:
        await pubsub.close()
