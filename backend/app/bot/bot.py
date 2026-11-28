"""Telegram bot: Mini App'ga kirish, profil va reyting buyruqlari."""

import asyncio
import logging

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandStart
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, WebAppInfo
from sqlalchemy import select

from app.auth import TelegramIdentity
from app.config import settings
from app.database import SessionLocal
from app.models import User
from app.redis_client import top_scores
from app.services.player import get_or_create_user

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("tycoon.bot")

dp = Dispatcher()


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎮 O'yinni ochish", web_app=WebAppInfo(url=settings.webapp_url))]
        ],
        resize_keyboard=True,
    )


def identity_from_message(message: types.Message) -> TelegramIdentity:
    user = message.from_user
    return TelegramIdentity(
        id=user.id,
        first_name=user.first_name,
        last_name=user.last_name,
        username=user.username,
        language_code=user.language_code,
    )


@dp.message(CommandStart())
async def command_start(message: types.Message) -> None:
    async with SessionLocal() as session:
        user = await get_or_create_user(session, identity_from_message(message))

    text = (
        f"👋 Assalomu alaykum, {user.first_name}!\n\n"
        "🏢 <b>BUSINESS TYCOON</b> — virtual biznes simulyatoriga xush kelibsiz.\n\n"
        "Sizga <b>10 000 VD</b> va bitta kichik oziq-ovqat do'koni berildi. "
        "Mahsulot soting, xodim yollang, yangi filiallar oching va "
        "biznes imperiyangizni quring!\n\n"
        "💰 Barcha pullar virtual — haqiqiy pul ishtirok etmaydi.\n\n"
        "Pastdagi tugma orqali o'yinni oching 👇"
    )
    await message.answer(text, reply_markup=main_keyboard())


@dp.message(Command("profil"))
async def command_profile(message: types.Message) -> None:
    async with SessionLocal() as session:
        user = await get_or_create_user(session, identity_from_message(message))
    text = (
        f"👤 <b>{user.first_name}</b>\n"
        f"🎯 Daraja: {user.level} • XP: {user.xp}\n"
        f"💵 Balans: <b>{user.balance:.2f} VD</b>\n"
        f"📦 Jami sotuv: {user.total_sales} ta\n"
        f"📈 Jami daromad: {user.total_earned:.2f} VD\n\n"
        "O'yinda davom etish uchun tugmani bosing 👇"
    )
    await message.answer(text, reply_markup=main_keyboard())


@dp.message(Command("reyting"))
async def command_top(message: types.Message) -> None:
    rows = await top_scores(10)
    if not rows:
        await message.answer("Hali reyting ma'lumotlari yo'q.")
        return

    async with SessionLocal() as session:
        ids = [int(member) for member, _ in rows]
        users = (await session.execute(select(User).where(User.telegram_id.in_(ids)))).scalars().all()
        names = {user.telegram_id: user.first_name for user in users}

    lines = ["🏆 <b>Eng boy tadbirkorlar</b>\n"]
    for index, (member, score) in enumerate(rows, start=1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(index, f"{index}.")
        lines.append(f"{medal} {names.get(int(member), 'Foydalanuvchi')} — {score:,.2f} VD")
    await message.answer("\n".join(lines), reply_markup=main_keyboard())


@dp.message(Command("yordam"))
async def command_help(message: types.Message) -> None:
    await message.answer(
        "📖 <b>Buyruqlar</b>\n"
        "/start — o'yinni boshlash\n"
        "/profil — profilingiz\n"
        "/reyting — eng boy o'yinchilar\n"
        "/yordam — yordam\n\n"
        "Asosiy o'yin Mini App ichida bo'ladi: savdo, xodimlar, filiallar va bozor.",
        reply_markup=main_keyboard(),
    )


async def main() -> None:
    if not settings.bot_configured:
        logger.warning("BOT_TOKEN sozlanmagan — bot ishga tushirilmadi")
        return
    bot = Bot(token=settings.bot_token)
    logger.info("Bot ishga tushdi")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
