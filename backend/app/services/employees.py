"""Xodimlarni yollash va ishdan bo'shatish."""

from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import GameError
from app.game import ROLES, TransactionKind, max_employees
from app.models import Branch, Employee, User
from app.redis_client import update_score
from app.services.common import add_transaction, get_headquarters, grant_experience, virtual


async def hire_employee(
    session: AsyncSession, user: User, role: str, branch_id: int | None = None
) -> dict:
    definition = ROLES.get(role)
    if definition is None:
        raise GameError("Bunday lavozim mavjud emas")
    if user.level < definition.unlock_level:
        raise GameError(f"{definition.name} lavozimi {definition.unlock_level}-darajadan ochiladi")

    branches = (
        await session.execute(select(Branch).where(Branch.user_id == user.id))
    ).scalars().all()
    employee_count_result = await session.execute(
        select(func.count(Employee.id)).where(Employee.user_id == user.id)
    )
    employee_count = int(employee_count_result.scalar_one() or 0)
    limit = max_employees(user.level, len(branches))
    if employee_count >= limit:
        raise GameError(f"Xodimlar soni chegarasiga yetdingiz: {limit}")

    if branch_id is not None:
        target = next((item for item in branches if item.id == branch_id), None)
        if target is None:
            raise GameError("Filial topilmadi yoki sizga tegishli emas")
    else:
        target = next((item for item in branches if item.is_headquarters), None)
        if target is None:
            target = await get_headquarters(session, user)

    hire_cost = definition.hire_cost
    if user.balance < hire_cost:
        raise GameError(f"Ishga olish uchun {hire_cost:.2f} VD kerak")

    # Bir xil lavozimdagi xodimlar ko'paygan sari maosh biroz oshadi.
    same_role_result = await session.execute(
        select(func.count(Employee.id)).where(
            Employee.user_id == user.id, Employee.role == role
        )
    )
    same_role = int(same_role_result.scalar_one() or 0)
    salary = virtual(definition.salary * (Decimal("1") + Decimal("0.08") * same_role))

    user.balance = virtual(user.balance - hire_cost)
    user.total_spent = virtual(user.total_spent + hire_cost)
    employee = Employee(
        user_id=user.id,
        branch_id=target.id,
        role=role,
        level=1,
        salary=salary,
    )
    session.add(employee)
    await add_transaction(
        session, user, TransactionKind.HIRE, -hire_cost,
        f"{definition.emoji} {definition.name} ishga olindi",
    )
    grant_experience(user, 5)
    await session.commit()
    await update_score(user.telegram_id, float(user.balance))

    return {
        "id": employee.id,
        "role": role,
        "role_name": definition.name,
        "salary": float(salary),
        "branch_name": target.name,
        "new_balance": float(user.balance),
    }


async def fire_employee(session: AsyncSession, user: User, employee_id: int) -> dict:
    employee = await session.get(Employee, employee_id)
    if employee is None or employee.user_id != user.id:
        raise GameError("Xodim topilmadi")
    definition = ROLES.get(employee.role)
    name = definition.name if definition else employee.role
    session.delete(employee)
    await add_transaction(
        session, user, TransactionKind.FIRE, Decimal("0.00"),
        f"{name} ishdan bo'shatildi",
    )
    await session.commit()
    return {"id": employee_id, "message": f"{name} ishdan bo'shatildi"}
