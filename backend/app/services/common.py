"""Xizmatlar orasida ishlatiladigan umumiy yordamchilar."""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import TelegramIdentity
from app.game import TransactionKind, xp_for_level
from app.models import Branch, Inventory, Transaction, User, utcnow


async def add_transaction(
    session: AsyncSession,
    user: User,
    kind: str,
    amount: Decimal,
    description: str,
) -> Transaction:
    """Har qanday pul harakati yozib boriladi (virtual valyuta)."""
    transaction = Transaction(
        user_id=user.id,
        kind=kind,
        amount=amount,
        balance_after=user.balance,
        description=description,
    )
    session.add(transaction)
    return transaction


def grant_experience(user: User, amount: int) -> int:
    """Tajriba qo'shadi; yangi darajalar sonini qaytaradi."""
    user.xp += amount
    user.total_xp += amount
    gained = 0
    while user.xp >= xp_for_level(user.level):
        user.xp -= xp_for_level(user.level)
        user.level += 1
        gained += 1
    return gained


async def get_headquarters(session: AsyncSession, user: User) -> Branch:
    """Foydalanuvchining asosiy do'konini qaytaradi."""
    result = await session.execute(
        select(Branch).where(Branch.user_id == user.id, Branch.is_headquarters.is_(True)).limit(1)
    )
    branch = result.scalar_one_or_none()
    if branch is None:
        branch = Branch(
            user_id=user.id,
            name="Mening kichik do'konim",
            kind="small_shop",
            is_headquarters=True,
        )
        session.add(branch)
        await session.flush()
    return branch


async def get_inventory(
    session: AsyncSession, branch_id: int, product_code: str, create: bool = False
) -> Inventory | None:
    result = await session.execute(
        select(Inventory).where(
            Inventory.branch_id == branch_id, Inventory.product_code == product_code
        )
    )
    inventory = result.scalar_one_or_none()
    if inventory is None and create:
        inventory = Inventory(
            branch_id=branch_id,
            product_code=product_code,
            quantity=0,
            average_cost=Decimal("0.00"),
        )
        session.add(inventory)
        await session.flush()
    return inventory


async def touch_user(session: AsyncSession, user: User, identity: TelegramIdentity) -> None:
    """Profil ma'lumotlarini Telegram'dan yangilaydi."""
    if identity.username and identity.username != user.username:
        user.username = identity.username
    if identity.first_name and identity.first_name != user.first_name:
        user.first_name = identity.first_name
    if identity.last_name != user.last_name:
        user.last_name = identity.last_name
    if identity.photo_url != user.photo_url:
        user.photo_url = identity.photo_url
    if identity.language_code and identity.language_code != user.language_code:
        user.language_code = identity.language_code
    user.last_active_at = utcnow()


def virtual(value: Decimal | float | int) -> Decimal:
    """Pul qiymatini ikki xona aniqlikka keltiradi."""
    return Decimal(str(value)).quantize(Decimal("0.01"))
