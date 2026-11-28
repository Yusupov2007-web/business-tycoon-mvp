"""O'yin API'si: holat, savdo, xodimlar, filiallar va bozor."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import TelegramIdentity, get_identity
from app.database import get_session
from app.redis_client import publish_event
from app.schemas import (
    ActionResult,
    BranchIn,
    GameStateOut,
    HireIn,
    ListingIn,
    RestockIn,
    SellIn,
)
from app.services import branches as branch_service
from app.services import economy as economy_service
from app.services import employees as employee_service
from app.services import market as market_service
from app.services import player as player_service
from app.services import shop as shop_service
from app.services.state import build_state

router = APIRouter(prefix="/api", tags=["Business Tycoon"])


async def _notify(identity: TelegramIdentity, action: str, **extra) -> None:
    await publish_event({
        "type": "state:changed",
        "user_id": identity.id,
        "action": action,
        "at": datetime.now(timezone.utc).isoformat(),
        **extra,
    })


@router.get("/state", response_model=GameStateOut, summary="To'liq o'yin holati")
async def get_state(
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    return await build_state(session, user)


@router.post("/sell", response_model=ActionResult, summary="Mahsulot sotish")
async def sell(
    body: SellIn,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await shop_service.sell_product(session, user, body.product_code, body.quantity)
    await _notify(identity, "sell")
    return ActionResult(
        message=f"{result['product']} × {result['quantity']} sotildi: +{result['revenue']:.2f} VD",
        data=result,
    )


@router.post("/restock", response_model=ActionResult, summary="Ulgurji xarid")
async def restock(
    body: RestockIn,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await shop_service.restock_product(session, user, body.product_code, body.quantity)
    await _notify(identity, "restock")
    return ActionResult(
        message=f"{result['product']} × {result['quantity']} xarid qilindi: -{result['cost']:.2f} VD",
        data=result,
    )


@router.post("/work", response_model=ActionResult, summary="Shaxsiy mehnat")
async def work(
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await economy_service.work(session, user)
    await _notify(identity, "work")
    return ActionResult(message=f"Ishladingiz: +{result['reward']:.2f} VD", data=result)


@router.post("/tick", response_model=ActionResult, summary="Daromadni hisoblash")
async def tick(
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await economy_service.apply_tick(session, user)
    if result is None:
        return ActionResult(message="Daromad hali hisoblanmadi — ozgina kuting", data=None)
    await _notify(identity, "tick")
    return ActionResult(
        message=f"Biznes daromadi: {result['net']:+.2f} VD",
        data=result,
    )


@router.post("/employees", response_model=ActionResult, summary="Xodim yollash")
async def hire(
    body: HireIn,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await employee_service.hire_employee(session, user, body.role, body.branch_id)
    await _notify(identity, "hire")
    return ActionResult(message=f"{result['role_name']} ishga olindi", data=result)


@router.delete("/employees/{employee_id}", response_model=ActionResult, summary="Xodimni bo'shatish")
async def fire(
    employee_id: int,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await employee_service.fire_employee(session, user, employee_id)
    await _notify(identity, "fire")
    return ActionResult(message=result["message"], data=result)


@router.post("/branches", response_model=ActionResult, summary="Yangi filial ochish")
async def open_branch(
    body: BranchIn,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await branch_service.open_branch(session, user, body.kind, body.name)
    await _notify(identity, "branch")
    return ActionResult(message=f"{result['name']} ochildi!", data=result)


@router.post("/branches/{branch_id}/upgrade", response_model=ActionResult, summary="Filialni rivojlantirish")
async def upgrade_branch(
    branch_id: int,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await branch_service.upgrade_branch(session, user, branch_id)
    await _notify(identity, "branch_upgrade")
    return ActionResult(
        message=f"Filial {result['level']}-darajaga ko'tarildi",
        data=result,
    )


@router.post("/market", response_model=ActionResult, summary="Bozorga mahsulot qo'yish")
async def create_listing(
    body: ListingIn,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await market_service.create_listing(
        session, user, body.product_code, body.quantity, body.price_per_unit
    )
    await _notify(identity, "market_list")
    return ActionResult(message=result["message"], data=result)


@router.post("/market/{listing_id}/buy", response_model=ActionResult, summary="Bozordan sotib olish")
async def buy_listing(
    listing_id: int,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await market_service.buy_listing(session, user, listing_id)
    await _notify(identity, "market_buy")
    return ActionResult(message=result["message"], data=result)


@router.delete("/market/{listing_id}", response_model=ActionResult, summary="E'lonni bekor qilish")
async def cancel_listing(
    listing_id: int,
    identity: TelegramIdentity = Depends(get_identity),
    session: AsyncSession = Depends(get_session),
):
    user = await player_service.get_or_create_user(session, identity)
    result = await market_service.cancel_listing(session, user, listing_id)
    await _notify(identity, "market_cancel")
    return ActionResult(message=result["message"], data=result)
