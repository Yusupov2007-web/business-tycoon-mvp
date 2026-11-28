"""Yangi filiallar ochish va ularni rivojlantirish."""

from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import GameError
from app.game import BRANCH_TYPES, PRODUCTS, TransactionKind, branch_open_cost
from app.models import Branch, Inventory, User
from app.redis_client import update_score
from app.services.common import add_transaction, grant_experience, virtual


async def open_branch(
    session: AsyncSession, user: User, kind: str, name: str | None = None
) -> dict:
    definition = BRANCH_TYPES.get(kind)
    if definition is None:
        raise GameError("Bunday filial turi mavjud emas")
    if user.level < definition.unlock_level:
        raise GameError(f"Bu filial {definition.unlock_level}-darajadan ochiladi")

    count_result = await session.execute(
        select(func.count(Branch.id)).where(Branch.user_id == user.id)
    )
    count = int(count_result.scalar_one() or 0)
    cost = branch_open_cost(kind, count)
    if user.balance < cost:
        raise GameError(f"Filial ochish uchun {cost:.2f} VD kerak")

    user.balance = virtual(user.balance - cost)
    user.total_spent = virtual(user.total_spent + cost)

    branch = Branch(
        user_id=user.id,
        name=(name or f"{definition.name} #{count}").strip() or definition.name,
        kind=kind,
        level=1,
        is_headquarters=False,
    )
    session.add(branch)
    await session.flush()

    # Yangi filialga kichik boshlang'ich zaxira beriladi.
    for code in ("bread", "milk", "eggs"):
        session.add(
            Inventory(
                branch_id=branch.id,
                product_code=code,
                quantity=15,
                average_cost=PRODUCTS[code].wholesale,
            )
        )

    await add_transaction(
        session, user, TransactionKind.BRANCH, -cost,
        f"{definition.emoji} {branch.name} ochildi",
    )
    grant_experience(user, 20)
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "id": branch.id,
        "name": branch.name,
        "kind": kind,
        "kind_name": definition.name,
        "cost": float(cost),
        "new_balance": float(user.balance),
    }


async def upgrade_branch(session: AsyncSession, user: User, branch_id: int) -> dict:
    branch = await session.get(Branch, branch_id)
    if branch is None or branch.user_id != user.id:
        raise GameError("Filial topilmadi yoki sizga tegishli emas")
    if branch.level >= 10:
        raise GameError("Filial maksimal darajaga yetdi")

    definition = BRANCH_TYPES.get(branch.kind)
    if definition is None:
        raise GameError("Filial turi noto'g'ri")
    cost = virtual(definition.base_cost * Decimal(str(branch.level)) * Decimal("0.6"))
    if user.balance < cost:
        raise GameError(f"Yangi tartibga solish uchun {cost:.2f} VD kerak")

    user.balance = virtual(user.balance - cost)
    user.total_spent = virtual(user.total_spent + cost)
    branch.level += 1
    await add_transaction(
        session, user, TransactionKind.BRANCH, -cost,
        f"{branch.name} {branch.level}-darajaga ko'tarildi",
    )
    grant_experience(user, 10)
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "id": branch.id,
        "level": branch.level,
        "cost": float(cost),
        "new_balance": float(user.balance),
    }
