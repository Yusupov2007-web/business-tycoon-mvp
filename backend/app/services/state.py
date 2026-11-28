"""Frontend uchun yagona to'liq o'yin holatini yig'adi."""

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.game import BRANCH_TYPES, PRODUCTS, ROLES, CatalogItem, level_title, xp_for_level
from app.models import Branch, Employee, Inventory, MarketListing, Sale, Transaction, User
from app.redis_client import player_rank, top_scores
from app.schemas import (
    BranchOut,
    BusinessSummary,
    CatalogOut,
    EmployeeOut,
    GameStateOut,
    InventoryOut,
    LeaderboardOut,
    ListingOut,
    ProfileOut,
    SaleOut,
    TransactionOut,
)
from app.services.common import virtual
from app.services.economy import estimate_income


async def _users_by_telegram_ids(session: AsyncSession, ids: list[int]) -> dict[int, User]:
    if not ids:
        return {}
    result = await session.execute(select(User).where(User.telegram_id.in_(ids)))
    return {user.telegram_id: user for user in result.scalars().all()}


async def build_state(session: AsyncSession, user: User) -> GameStateOut:
    branches = (await session.execute(
        select(Branch).where(Branch.user_id == user.id).order_by(Branch.is_headquarters.desc(), Branch.id)
    )).scalars().all()
    employees = (await session.execute(
        select(Employee).where(Employee.user_id == user.id).order_by(Employee.id.desc())
    )).scalars().all()

    inventory_rows = (await session.execute(
        select(Inventory).join(Branch, Inventory.branch_id == Branch.id)
        .where(Branch.user_id == user.id)
    )).scalars().all()
    stock_map: dict[str, int] = {}
    inventory_value = Decimal("0.00")
    for item in inventory_rows:
        stock_map[item.product_code] = stock_map.get(item.product_code, 0) + item.quantity
        inventory_value += item.average_cost * item.quantity

    catalog_items = (await session.execute(
        select(CatalogItem).order_by(CatalogItem.unlock_level, CatalogItem.code)
    )).scalars().all()

    catalog = [
        CatalogOut(
            code=item.code,
            name=item.name,
            emoji=item.emoji,
            category=item.category,
            unlock_level=item.unlock_level,
            wholesale_price=item.wholesale_price,
            retail_price=item.retail_price,
            can_sell=user.level >= item.unlock_level,
            in_stock=stock_map.get(item.code, 0),
        )
        for item in catalog_items
    ]
    inventory = [
        InventoryOut(
            product_code=item.product_code,
            name=PRODUCTS.get(item.product_code).name if PRODUCTS.get(item.product_code) else item.product_code,
            emoji=PRODUCTS.get(item.product_code).emoji if PRODUCTS.get(item.product_code) else "📦",
            category=PRODUCTS.get(item.product_code).category if PRODUCTS.get(item.product_code) else "Boshqa",
            quantity=item.quantity,
            average_cost=item.average_cost,
            retail_price=PRODUCTS.get(item.product_code).retail if PRODUCTS.get(item.product_code) else Decimal("0.00"),
        )
        for item in inventory_rows
        if item.quantity > 0
    ]

    recent_sales_rows = (await session.execute(
        select(Sale).where(Sale.user_id == user.id).order_by(Sale.created_at.desc()).limit(8)
    )).scalars().all()
    recent_sales = [
        SaleOut(
            id=item.id,
            product_code=item.product_code,
            product_name=PRODUCTS.get(item.product_code).name if PRODUCTS.get(item.product_code) else item.product_code,
            emoji=PRODUCTS.get(item.product_code).emoji if PRODUCTS.get(item.product_code) else "📦",
            quantity=item.quantity,
            revenue=item.revenue,
            profit=item.profit,
            created_at=item.created_at,
        )
        for item in recent_sales_rows
    ]

    recent_transaction_rows = (await session.execute(
        select(Transaction).where(Transaction.user_id == user.id)
        .order_by(Transaction.created_at.desc()).limit(10)
    )).scalars().all()
    recent_transactions = [
        TransactionOut(
            id=item.id,
            kind=item.kind,
            amount=item.amount,
            balance_after=item.balance_after,
            description=item.description,
            created_at=item.created_at,
        )
        for item in recent_transaction_rows
    ]

    # Reyting Redis sorted set dan olinadi.
    score_rows = await top_scores(10)
    leaderboard_users = await _users_by_telegram_ids(
        session, [int(member) for member, _ in score_rows]
    )
    leaderboard: list[LeaderboardOut] = []
    for index, (member, score) in enumerate(score_rows, start=1):
        telegram_id = int(member)
        other = leaderboard_users.get(telegram_id)
        if other is None:
            continue
        leaderboard.append(
            LeaderboardOut(
                rank=index,
                telegram_id=telegram_id,
                name=other.first_name,
                username=other.username,
                balance=virtual(score),
                level=other.level,
                is_me=telegram_id == user.telegram_id,
            )
        )
    if all(item.telegram_id != user.telegram_id for item in leaderboard):
        rank = await player_rank(user.telegram_id)
        leaderboard.append(
            LeaderboardOut(
                rank=rank or len(leaderboard) + 1,
                telegram_id=user.telegram_id,
                name=user.first_name,
                username=user.username,
                balance=user.balance,
                level=user.level,
                is_me=True,
            )
        )

    listing_rows = (await session.execute(
        select(MarketListing).where(MarketListing.status == "active")
        .order_by(MarketListing.created_at.desc()).limit(30)
    )).scalars().all()
    sellers = await _users_by_telegram_ids(
        session, [listing.seller_id for listing in listing_rows]
    )
    market = []
    for listing in listing_rows:
        seller = sellers.get(listing.seller_id)
        product = PRODUCTS.get(listing.product_code)
        market.append(
            ListingOut(
                id=listing.id,
                seller_id=listing.seller_id,
                seller_name=seller.first_name if seller else "Noma'lum",
                product_code=listing.product_code,
                product_name=product.name if product else listing.product_code,
                emoji=product.emoji if product else "📦",
                quantity=listing.quantity,
                price_per_unit=listing.price_per_unit,
                total=virtual(listing.price_per_unit * listing.quantity),
                created_at=listing.created_at,
                is_mine=listing.seller_id == user.telegram_id,
            )
        )

    employee_count_by_branch: dict[int, int] = {}
    for employee in employees:
        employee_count_by_branch[employee.branch_id] = employee_count_by_branch.get(employee.branch_id, 0) + 1

    branch_outputs = []
    for branch in branches:
        definition = BRANCH_TYPES.get(branch.kind, BRANCH_TYPES["small_shop"])
        income = estimate_income([branch], [item for item in employees if item.branch_id == branch.id])
        branch_outputs.append(
            BranchOut(
                id=branch.id,
                name=branch.name,
                kind=branch.kind,
                kind_name=definition.name,
                emoji=definition.emoji,
                level=branch.level,
                is_headquarters=branch.is_headquarters,
                employee_count=employee_count_by_branch.get(branch.id, 0),
                income_per_tick=income,
                created_at=branch.created_at,
            )
        )

    employee_outputs = []
    for employee in employees:
        role = ROLES.get(employee.role)
        branch = next((item for item in branches if item.id == employee.branch_id), None)
        employee_outputs.append(
            EmployeeOut(
                id=employee.id,
                role=employee.role,
                role_name=role.name if role else employee.role,
                emoji=role.emoji if role else "👤",
                level=employee.level,
                salary=employee.salary,
                branch_name=branch.name if branch else "Noma'lum filial",
                hired_at=employee.hired_at,
            )
        )

    rank = await player_rank(user.telegram_id)
    profile = ProfileOut(
        telegram_id=user.telegram_id,
        first_name=user.first_name,
        username=user.username,
        photo_url=user.photo_url,
        balance=user.balance,
        level=user.level,
        level_title=level_title(user.level),
        xp=user.xp,
        xp_to_next=xp_for_level(user.level),
        total_xp=user.total_xp,
        total_earned=user.total_earned,
        total_spent=user.total_spent,
        total_sales=user.total_sales,
        rank=rank,
        created_at=user.created_at,
    )

    business = BusinessSummary(
        branch_count=len(branches),
        employee_count=len(employees),
        income_per_tick=estimate_income(branches, employees),
        inventory_value=virtual(inventory_value),
        max_employees=2 + user.level * 2 + len(branches),
    )

    return GameStateOut(
        profile=profile,
        business=business,
        branches=branch_outputs,
        employees=employee_outputs,
        inventory=inventory,
        catalog=catalog,
        recent_sales=recent_sales,
        recent_transactions=recent_transactions,
        leaderboard=leaderboard,
        market=market,
        server_time=datetime.now(timezone.utc),
    )
