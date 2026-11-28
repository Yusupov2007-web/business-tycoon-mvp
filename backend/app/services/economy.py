"""Passiv daromad, ish harakati va daromad prognozi."""

import random
from datetime import timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.errors import GameError
from app.game import BRANCH_TYPES, ROLES, TransactionKind
from app.models import Branch, Employee, User, utcnow
from app.redis_client import check_rate_limit, update_score
from app.services.common import add_transaction, grant_experience, virtual


def estimate_income(branches: list[Branch], employees: list[Employee]) -> Decimal:
    """Bir hisoblash davridagi taxminiy daromad (talab omilisiz)."""
    base = Decimal("0.00")
    for branch in branches:
        definition = BRANCH_TYPES.get(branch.kind, BRANCH_TYPES["small_shop"])
        base += definition.base_income * (Decimal("1") + Decimal("0.20") * (branch.level - 1))

    bonus = Decimal("0.00")
    manager_multiplier = 0.0
    for employee in employees:
        role_definition = ROLES.get(employee.role)
        if role_definition is None:
            continue
        bonus += role_definition.income_bonus * employee.level
        manager_multiplier += role_definition.branch_multiplier

    multiplier = Decimal("1") + Decimal(str(min(manager_multiplier, 0.60)))
    return virtual((base + bonus) * multiplier)


async def apply_tick(session: AsyncSession, user: User) -> dict | None:
    """O'tgan vaqt uchun passiv daromad va maoshlarni hisoblaydi."""
    now = utcnow()
    last_tick = user.last_tick_at
    # Ba'zi driver'lar (masalan SQLite) timezone ma'lumotisiz qaytaradi.
    if last_tick.tzinfo is None:
        last_tick = last_tick.replace(tzinfo=timezone.utc)
    elapsed = (now - last_tick).total_seconds()
    if elapsed < settings.tick_seconds:
        return None

    # Uzoq vaqt offline bo'lganda 8 soatlik daromad bilan cheklaymiz.
    periods = min(int(elapsed // settings.tick_seconds), 16)
    user.last_tick_at = now

    branches = (await session.execute(
        select(Branch).where(Branch.user_id == user.id)
    )).scalars().all()
    employees = (await session.execute(
        select(Employee).where(Employee.user_id == user.id)
    )).scalars().all()

    income_per_period = estimate_income(branches, employees)
    demand = Decimal(str(round(random.uniform(0.85, 1.15), 3)))
    gross = virtual(income_per_period * demand * periods)
    salary = virtual(sum((item.salary for item in employees), Decimal("0.00")) * periods)
    net = virtual(gross - salary)

    user.balance = virtual(user.balance + net)
    if net >= 0:
        user.total_earned = virtual(user.total_earned + net)
    else:
        user.total_spent = virtual(user.total_spent + abs(net))

    if gross > 0:
        await add_transaction(
            session, user, TransactionKind.TICK_INCOME, gross,
            f"Biznes daromadi ({periods} davr)",
        )
    if salary > 0:
        await add_transaction(
            session, user, TransactionKind.TICK_SALARY, -salary,
            f"Xodimlarga maosh ({periods} davr)",
        )

    levels_up = grant_experience(user, periods * (1 + len(employees) // 2))
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "periods": periods,
        "gross": float(gross),
        "salary": float(salary),
        "net": float(net),
        "balance": float(user.balance),
        "levels_up": levels_up,
        "new_level": user.level,
    }


async def work(session: AsyncSession, user: User) -> dict:
    """Qo'lda ishlash: qisqa vaqtlik tezkor daromad (1 daqiqada bir marta)."""
    allowed = await check_rate_limit(f"tycoon:work:{user.telegram_id}", 60)
    if not allowed:
        raise GameError("Hali charchadingiz — 1 daqiqadan keyin qayta urining")

    employee_count_result = await session.execute(
        select(Employee.id).where(Employee.user_id == user.id)
    )
    employee_count = len(employee_count_result.all())
    reward = virtual(Decimal(18 + user.level * 7 + employee_count * 4))

    user.balance = virtual(user.balance + reward)
    user.total_earned = virtual(user.total_earned + reward)
    levels_up = grant_experience(user, 2)
    await add_transaction(
        session, user, TransactionKind.WORK, reward, "Shaxsiy mehnat daromadi"
    )
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "reward": float(reward),
        "balance": float(user.balance),
        "levels_up": levels_up,
        "new_level": user.level,
    }
