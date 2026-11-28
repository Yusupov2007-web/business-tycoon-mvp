"""API ma'lumotlari shakllari (Pydantic v2).

Pul qiymatlari JSON'da son (number) ko'rinishida qaytariladi.
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, Field, PlainSerializer

Money = Annotated[
    Decimal,
    PlainSerializer(lambda value: float(value), return_type=float, when_used="json"),
]


class ProfileOut(BaseModel):
    telegram_id: int
    first_name: str
    username: str | None = None
    photo_url: str | None = None
    balance: Money
    level: int
    level_title: str
    xp: int
    xp_to_next: int
    total_xp: int
    total_earned: Money
    total_spent: Money
    total_sales: int
    rank: int | None = None
    created_at: datetime


class BranchOut(BaseModel):
    id: int
    name: str
    kind: str
    kind_name: str
    emoji: str
    level: int
    is_headquarters: bool
    employee_count: int
    income_per_tick: Money
    created_at: datetime


class EmployeeOut(BaseModel):
    id: int
    role: str
    role_name: str
    emoji: str
    level: int
    salary: Money
    branch_name: str
    hired_at: datetime


class InventoryOut(BaseModel):
    product_code: str
    name: str
    emoji: str
    category: str
    quantity: int
    average_cost: Money
    retail_price: Money


class CatalogOut(BaseModel):
    code: str
    name: str
    emoji: str
    category: str
    unlock_level: int
    wholesale_price: Money
    retail_price: Money
    can_sell: bool
    in_stock: int


class SaleOut(BaseModel):
    id: int
    product_code: str
    product_name: str
    emoji: str
    quantity: int
    revenue: Money
    profit: Money
    created_at: datetime


class TransactionOut(BaseModel):
    id: int
    kind: str
    amount: Money
    balance_after: Money
    description: str
    created_at: datetime


class LeaderboardOut(BaseModel):
    rank: int
    telegram_id: int
    name: str
    username: str | None = None
    balance: Money
    level: int
    is_me: bool


class ListingOut(BaseModel):
    id: int
    seller_id: int
    seller_name: str
    product_code: str
    product_name: str
    emoji: str
    quantity: int
    price_per_unit: Money
    total: Money
    created_at: datetime
    is_mine: bool


class BusinessSummary(BaseModel):
    branch_count: int
    employee_count: int
    income_per_tick: Money
    inventory_value: Money
    max_employees: int


class GameStateOut(BaseModel):
    profile: ProfileOut
    business: BusinessSummary
    branches: list[BranchOut]
    employees: list[EmployeeOut]
    inventory: list[InventoryOut]
    catalog: list[CatalogOut]
    recent_sales: list[SaleOut]
    recent_transactions: list[TransactionOut]
    leaderboard: list[LeaderboardOut]
    market: list[ListingOut]
    server_time: datetime


class ActionResult(BaseModel):
    ok: bool = True
    message: str
    data: dict[str, Any] | None = None


class SellIn(BaseModel):
    product_code: str
    quantity: int = Field(gt=0, le=100000)


class RestockIn(BaseModel):
    product_code: str
    quantity: int = Field(gt=0, le=100000)


class HireIn(BaseModel):
    role: str
    branch_id: int | None = None


class BranchIn(BaseModel):
    kind: str = "small_shop"
    name: str | None = Field(default=None, max_length=120)


class ListingIn(BaseModel):
    product_code: str
    quantity: int = Field(gt=0, le=100000)
    price_per_unit: Decimal = Field(gt=0, le=1000000)
