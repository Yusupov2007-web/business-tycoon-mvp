"""Telegram WebApp initData tekshiruvi va mahalliy ishlab chiqish rejimi."""

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl

from fastapi import Header, HTTPException, status

from app.config import settings


@dataclass(frozen=True)
class TelegramIdentity:
    id: int
    first_name: str
    last_name: str | None = None
    username: str | None = None
    photo_url: str | None = None
    language_code: str | None = None
    is_dev: bool = False


def validate_init_data(init_data: str) -> TelegramIdentity:
    """Telegram tomonidan imzolangan ma'lumotlarni kriptografik tekshiradi."""
    if not settings.bot_configured:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="BOT_TOKEN sozlanmagan",
        )

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="initData tarkibida hash yo'q")

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))

    # Telegramning rasmiy algoritmi: secret = HMAC_SHA256("WebAppData", bot_token)
    secret_key = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    expected_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected_hash, received_hash):
        raise HTTPException(status_code=401, detail="initData imzosi noto'g'ri")

    auth_date = int(pairs.get("auth_date", "0") or 0)
    if abs(int(time.time()) - auth_date) > settings.init_data_max_age:
        raise HTTPException(status_code=401, detail="initData eskirgan")

    raw_user = pairs.get("user")
    if not raw_user:
        raise HTTPException(status_code=401, detail="initData tarkibida foydalanuvchi yo'q")

    try:
        user = json.loads(raw_user)
        identity = TelegramIdentity(
            id=int(user["id"]),
            first_name=str(user.get("first_name") or "O'yinchi"),
            last_name=user.get("last_name"),
            username=user.get("username"),
            photo_url=user.get("photo_url"),
            language_code=user.get("language_code"),
        )
    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(status_code=401, detail="Foydalanuvchi ma'lumotlari noto'g'ri") from error

    return identity


def dev_identity(user_id: int | None) -> TelegramIdentity:
    """Faqat DEV_MODE=true bo'lganda ishlaydi."""
    if not settings.dev_mode:
        raise HTTPException(status_code=401, detail="Avtorizatsiya talab qilinadi")
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="DEV_MODE: X-Dev-User-Id sarlavhasini kiriting",
        )
    return TelegramIdentity(
        id=user_id,
        first_name=f"Demo o'yinchi {user_id}",
        username=f"demo_{user_id}",
        language_code="uz",
        is_dev=True,
    )


async def get_identity(
    x_telegram_init_data: str | None = Header(default=None, alias="X-Telegram-Init-Data"),
    x_dev_user_id: int | None = Header(default=None, alias="X-Dev-User-Id"),
) -> TelegramIdentity:
    """FastAPI dependency: HTTP so'rovlari uchun foydalanuvchini aniqlaydi."""
    if x_telegram_init_data:
        return validate_init_data(x_telegram_init_data)
    return dev_identity(x_dev_user_id)


def identity_from_query(init_data: str | None, dev_user_id: int | None) -> TelegramIdentity:
    """WebSocket ulanishi uchun foydalanuvchini aniqlaydi."""
    if init_data:
        return validate_init_data(init_data)
    return dev_identity(dev_user_id)
