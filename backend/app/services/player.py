"""Yangi o'yinchini ro'yxatdan o'tkazish va boshlang'ich biznes yaratish."""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import TelegramIdentity
from app.config import settings
from app.game import PRODUCTS, TransactionKind
from app.models import Branch, Inventory, User
from app.redis_client import update_score
from app.services.common import add_transaction, touch_user, virtual


async def get_or_create_user(session: AsyncSession, identity: TelegramIdentity) -> User:
    """Telegram foydalanuvchisi bo'yicha profil topadi yoki yangisini yaratadi."""
    result = await session.execute(select(User).where(User.telegram_id == identity.id))
    user = result.scalar_one_or_none()

    if user is None:
        start_balance = virtual(settings.starting_balance)
        user = User(
            telegram_id=identity.id,
            username=identity.username,
            first_name=identity.first_name or "O'yinchi",
            last_name=identity.last_name,
            photo_url=identity.photo_url,
            language_code=identity.language_code or "uz",
            balance=start_balance,
            level=1,
            xp=0,
            total_xp=0,
            total_earned=Decimal("0.00"),
            total_spent=Decimal("0.00"),
            total_sales=0,
        )
        session.add(user)
        await session.flush()

        headquarters = Branch(
            user_id=user.id,
            name="Mening kichik do'konim",
            kind="small_shop",
            level=1,
            is_headquarters=True,
        )
        session.add(headquarters)
        await session.flush()

        # Boshlang'ich mahsulot zaxirasi — darhol sotishni boshlash uchun.
        for code in ("bread", "milk", "eggs"):
            session.add(
                Inventory(
                    branch_id=headquarters.id,
                    product_code=code,
                    quantity=25,
                    average_cost=PRODUCTS[code].wholesale,
                )
            )

        await add_transaction(
            session,
            user,
            TransactionKind.START_BONUS,
            start_balance,
            "Boshlang'ich virtual kapital — 10 000 VD",
        )
        await session.commit()
        await update_score(identity.id, float(start_balance))
    else:
        await touch_user(session, user, identity)
        await session.commit()
        await update_score(identity.id, float(user.balance))

    return user
