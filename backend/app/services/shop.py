"""Do'kon: mahsulot sotish va ulgurji xarid qilish."""

import random
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import GameError
from app.game import PRODUCTS, TransactionKind
from app.models import Employee, Sale, User
from app.redis_client import update_score
from app.services.common import add_transaction, get_headquarters, get_inventory, grant_experience, virtual


async def _role_count(session: AsyncSession, user_id: int, role: str) -> int:
    result = await session.execute(
        select(func.count(Employee.id)).where(Employee.user_id == user_id, Employee.role == role)
    )
    return int(result.scalar_one() or 0)


async def sell_product(
    session: AsyncSession, user: User, product_code: str, quantity: int
) -> dict:
    """Mahsulotni bozor talabi bo'yicha sotadi va foyda hisoblaydi."""
    product = PRODUCTS.get(product_code)
    if product is None:
        raise GameError("Bunday mahsulot katalogda yo'q")
    if user.level < product.unlock_level:
        raise GameError(f"Bu mahsulot {product.unlock_level}-darajadan ochiladi")
    if quantity <= 0:
        raise GameError("Miqdor musbat bo'lishi kerak")

    headquarters = await get_headquarters(session, user)
    inventory = await get_inventory(session, headquarters.id, product_code)
    if inventory is None or inventory.quantity < quantity:
        available = 0 if inventory is None else inventory.quantity
        raise GameError(f"Zaxira yetarli emas: {product.name} — {available} dona")

    # Talab kun ichida o'zgarib turadi; marketingchi uni oshiradi.
    demand = Decimal(str(round(random.uniform(0.92, 1.22), 3)))
    marketers = await _role_count(session, user.id, "marketer")
    demand_bonus = min(0.30, marketers * 0.08)
    level_bonus = Decimal("1") + Decimal("0.02") * (user.level - 1)
    unit_price = virtual(product.retail * demand * Decimal(1 + demand_bonus) * level_bonus)

    revenue = virtual(unit_price * quantity)
    profit = virtual(revenue - inventory.average_cost * quantity)

    inventory.quantity -= quantity
    user.balance = virtual(user.balance + revenue)
    user.total_earned = virtual(user.total_earned + revenue)
    user.total_sales += quantity
    levels_up = grant_experience(user, quantity * 3)

    session.add(
        Sale(
            user_id=user.id,
            branch_id=headquarters.id,
            product_code=product_code,
            quantity=quantity,
            revenue=revenue,
            profit=profit,
        )
    )
    await add_transaction(
        session, user, TransactionKind.SALE, revenue,
        f"{product.emoji} {product.name} × {quantity} sotildi",
    )
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "product": product.name,
        "quantity": quantity,
        "unit_price": float(unit_price),
        "revenue": float(revenue),
        "profit": float(profit),
        "levels_up": levels_up,
        "new_level": user.level,
        "xp_gained": quantity * 3,
    }


async def restock_product(
    session: AsyncSession, user: User, product_code: str, quantity: int
) -> dict:
    """Mahsulotni ulgurji narxda zaxiraga oladi."""
    product = PRODUCTS.get(product_code)
    if product is None:
        raise GameError("Bunday mahsulot katalogda yo'q")
    if user.level < product.unlock_level:
        raise GameError(f"Bu mahsulot {product.unlock_level}-darajadan ochiladi")
    if quantity <= 0:
        raise GameError("Miqdor musbat bo'lishi kerak")

    logistician_count = await _role_count(session, user.id, "logistician")
    discount = min(0.30, logistician_count * 0.10)
    level_discount = Decimal("0.015") * (user.level - 1)
    factor = Decimal("1") - Decimal(str(discount)) - level_discount
    unit_price = virtual(product.wholesale * max(factor, Decimal("0.55")))
    cost = virtual(unit_price * quantity)

    if user.balance < cost:
        raise GameError(f"Balans yetarli emas: {cost:.2f} VD kerak")

    headquarters = await get_headquarters(session, user)
    inventory = await get_inventory(session, headquarters.id, product_code, create=True)
    assert inventory is not None

    total_items = inventory.quantity + quantity
    inventory.average_cost = virtual(
        (inventory.average_cost * inventory.quantity + cost) / total_items
    )
    inventory.quantity = total_items

    user.balance = virtual(user.balance - cost)
    user.total_spent = virtual(user.total_spent + cost)
    grant_experience(user, 1)

    await add_transaction(
        session, user, TransactionKind.RESTOCK, -cost,
        f"{product.emoji} {product.name} × {quantity} xarid qilindi",
    )
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "product": product.name,
        "quantity": quantity,
        "unit_price": float(unit_price),
        "cost": float(cost),
        "new_balance": float(user.balance),
    }
