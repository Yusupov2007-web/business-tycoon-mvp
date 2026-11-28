"""O'yin qoidalari, balans va konstantalar.

Barcha pullar virtual dollar (VD). Haqiqiy pul bilan aloqasi yo'q.
"""

from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


@dataclass(frozen=True)
class ProductDef:
    code: str
    name: str
    category: str
    emoji: str
    unlock_level: int
    wholesale: Decimal
    retail: Decimal
    weight: float


PRODUCTS: dict[str, ProductDef] = {
    item.code: item
    for item in [
        ProductDef("bread", "Non", "Oziq-ovqat", "🍞", 1, Decimal("1.20"), Decimal("2.10"), 1.6),
        ProductDef("milk", "Sut", "Oziq-ovqat", "🥛", 1, Decimal("1.60"), Decimal("2.80"), 1.4),
        ProductDef("eggs", "Tuxum", "Oziq-ovqat", "🥚", 1, Decimal("2.20"), Decimal("3.60"), 1.2),
        ProductDef("coffee", "Qahva", "Ichimlik", "☕", 2, Decimal("4.50"), Decimal("8.00"), 1.0),
        ProductDef("cosmetics", "Kosmetika", "Go'zallik", "💄", 2, Decimal("12.00"), Decimal("24.00"), 0.8),
        ProductDef("furniture", "Mebel", "Uy jihozlari", "🪑", 4, Decimal("240.00"), Decimal("410.00"), 0.5),
        ProductDef("phone", "Smartfon", "Elektronika", "📱", 3, Decimal("180.00"), Decimal("290.00"), 0.6),
        ProductDef("laptop", "Noutbuk", "Elektronika", "💻", 5, Decimal("720.00"), Decimal("1150.00"), 0.4),
    ]
}


@dataclass(frozen=True)
class RoleDef:
    key: str
    name: str
    emoji: str
    unlock_level: int
    hire_cost: Decimal
    salary: Decimal
    income_bonus: Decimal = Decimal("0")
    branch_multiplier: float = 0.0
    demand_bonus: float = 0.0
    restock_discount: float = 0.0
    description: str = ""


ROLES: dict[str, RoleDef] = {
    item.key: item
    for item in [
        RoleDef(
            "cashier", "Kassir", "🧑‍💼", 1, Decimal("600"), Decimal("18"),
            income_bonus=Decimal("45"),
            description="Har bir hisoblash davrida qo'shimcha 45 VD daromad",
        ),
        RoleDef(
            "seller", "Sotuvchi", "🛍️", 2, Decimal("900"), Decimal("26"),
            income_bonus=Decimal("80"),
            description="Qo'shimcha 80 VD daromad, talab oshadi",
            demand_bonus=0.03,
        ),
        RoleDef(
            "logistician", "Logist", "🚚", 2, Decimal("1200"), Decimal("32"),
            restock_discount=0.10,
            description="Ulgurji xarid narxi 10% arzonlashadi",
        ),
        RoleDef(
            "manager", "Menejer", "📊", 3, Decimal("1800"), Decimal("55"),
            branch_multiplier=0.15,
            description="Barcha filiallar daromadi +15%",
        ),
        RoleDef(
            "marketer", "Marketingchi", "📣", 3, Decimal("1500"), Decimal("40"),
            demand_bonus=0.08,
            description="Savdo narxi va talabi +8%",
        ),
    ]
}


@dataclass(frozen=True)
class BranchDef:
    key: str
    name: str
    emoji: str
    unlock_level: int
    base_cost: Decimal
    base_income: Decimal
    description: str


BRANCH_TYPES: dict[str, BranchDef] = {
    item.key: item
    for item in [
        BranchDef("small_shop", "Kichik do'kon", "🏪", 1, Decimal("3500"), Decimal("90"),
                  "Kichik, lekin barqaror daromad manbai"),
        BranchDef("supermarket", "Supermarket", "🏬", 3, Decimal("9000"), Decimal("320"),
                  "Keng assortiment va yuqori talab"),
        BranchDef("boutique", "Butik", "🛍️", 4, Decimal("14000"), Decimal("480"),
                  "Premium mahsulotlar uchun joy"),
        BranchDef("mall", "Savdo markazi", "🏢", 6, Decimal("25000"), Decimal("950"),
                  "Haqiqiy biznes imperiyasining markazi"),
    ]
}


class TransactionKind:
    START_BONUS = "start_bonus"
    SALE = "sale"
    RESTOCK = "restock"
    HIRE = "hire"
    FIRE = "fire"
    BRANCH = "branch"
    TICK_INCOME = "tick_income"
    TICK_SALARY = "tick_salary"
    WORK = "work"
    MARKET_LIST = "market_list"
    MARKET_SALE = "market_sale"
    MARKET_BUY = "market_buy"
    MARKET_CANCEL = "market_cancel"


LEVEL_TITLES = {
    1: "Yangi tadbirkor",
    2: "Do'kon egasi",
    3: "Tadbirkor",
    4: "Biznesmen",
    5: "Korxona direktori",
    6: "Biznes magnati",
}


def level_title(level: int) -> str:
    return LEVEL_TITLES.get(level, "Imperiya egasi")


def xp_for_level(level: int) -> int:
    """Joriy darajadan keyingisiga o'tish uchun kerakli tajriba."""
    return 400 + (level - 1) * 250


def branch_open_cost(kind: str, existing_count: int) -> Decimal:
    """Filial ochish narxi: har keyingi filial qimmatroq."""
    definition = BRANCH_TYPES[kind]
    multiplier = Decimal("1.6") ** existing_count
    return (definition.base_cost * multiplier).quantize(Decimal("0.01"))


def max_employees(level: int, branch_count: int) -> int:
    return 2 + level * 2 + branch_count


class CatalogItem(Base):
    """Mahsulotlar katalogi (ma'lumotlar bazasida saqlanadi)."""

    __tablename__ = "catalog_items"

    code: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    category: Mapped[str] = mapped_column(String(80))
    emoji: Mapped[str] = mapped_column(String(8))
    unlock_level: Mapped[int] = mapped_column(Integer, default=1)
    wholesale_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    retail_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    demand_weight: Mapped[float] = mapped_column(default=1.0)
