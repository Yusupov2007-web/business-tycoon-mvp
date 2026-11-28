"""FastAPI ilovasi: REST API, WebSocket va iqtisodiyot fon vazifasi."""

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from app.api import game as game_api
from app.api import ws as ws_api
from app.config import settings
from app.database import SessionLocal, init_db
from app.errors import GameError
from app.models import User
from app.redis_client import close_redis, publish_event
from app.services.catalog import seed_catalog
from app.services.economy import apply_tick

logger = logging.getLogger("tycoon")


async def economy_loop() -> None:
    """Har TICK_SECONDS soniyada barcha o'yinchilar daromadini hisoblaydi."""
    while True:
        await asyncio.sleep(settings.tick_seconds)
        try:
            updated = []
            async with SessionLocal() as session:
                users = (await session.execute(select(User))).scalars().all()
                for user in users:
                    result = await apply_tick(session, user)
                    if result:
                        updated.append({"user_id": user.telegram_id, **result})

            # Redis pub/sub orqali barcha worker'lardagi WS mijozlariga yetkaziladi.
            await publish_event({
                "type": "economy_tick",
                "count": len(updated),
                "at": datetime.now(timezone.utc).isoformat(),
            })
        except asyncio.CancelledError:
            raise
        except Exception as error:
            logger.exception("Iqtisodiyot davri xatosi: %s", error)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with SessionLocal() as session:
        await seed_catalog(session)

    listener = asyncio.create_task(ws_api.redis_event_listener())
    ticker = asyncio.create_task(economy_loop())
    yield
    ticker.cancel()
    listener.cancel()
    await asyncio.gather(ticker, listener, return_exceptions=True)
    await close_redis()


app = FastAPI(
    title=settings.app_name,
    description="Telegram Mini App uchun virtual biznes simulyatori",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(GameError)
async def game_error_handler(request: Request, error: GameError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(error)})


@app.get("/health", tags=["tizim"], summary="Sog'liqni tekshirish")
async def health():
    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.environment,
        "time": datetime.now(timezone.utc).isoformat(),
    }


app.include_router(game_api.router)
app.include_router(ws_api.router)
