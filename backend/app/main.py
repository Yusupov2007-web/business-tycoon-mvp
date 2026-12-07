"""FastAPI ilovasi: REST API, WebSocket va iqtisodiyot fon vazifasi."""

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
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


async def _start_bot():
    """Telegram botni fon rejimida ishga tushiradi (BOT_TOKEN bo'lsa)."""
    if not settings.bot_configured:
        logger.info("BOT_TOKEN sozlanmagan — bot o'tkazib yuborildi")
        return None, None

    try:
        from aiogram import Bot
        from app.bot.bot import dp

        bot = Bot(token=settings.bot_token)
        task = asyncio.create_task(dp.start_polling(bot, handle_signals=False))
        logger.info("Telegram bot polling boshlandi")
        return bot, task
    except Exception:
        logger.exception("Botni ishga tushirishda xatolik")
        return None, None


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
    bot, bot_task = await _start_bot()
    try:
        yield
    finally:
        ticker.cancel()
        listener.cancel()
        if bot_task:
            bot_task.cancel()
        await asyncio.gather(ticker, listener, *((bot_task,) if bot_task else ()), return_exceptions=True)
        if bot:
            await bot.session.close()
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

# Qurilgan frontend bo'lsa, uni ham shu server xizmat qiladi (aloqida nginx shart emas).
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


@app.get("/{full_path:path}", include_in_schema=False)
async def serve_frontend(full_path: str):
    if not FRONTEND_DIST.is_dir():
        return JSONResponse(status_code=404, content={"detail": "Frontend qurilmagan"})
    candidate = (FRONTEND_DIST / full_path).resolve()
    if candidate.is_file() and candidate.is_relative_to(FRONTEND_DIST.resolve()):
        return FileResponse(candidate)
    return FileResponse(FRONTEND_DIST / "index.html")
