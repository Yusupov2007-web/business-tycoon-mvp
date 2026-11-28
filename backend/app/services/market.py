"""O'yinchilar o'rtasidagi savdo bozori (faqat virtual pullar)."""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import GameError
from app.game import PRODUCTS, TransactionKind
from app.models import Inventory, MarketListing, Trade, User
from app.redis_client import publish_event, update_score
from app.services.common import (
    add_transaction,
    get_headquarters,
    get_inventory,
    grant_experience,
    virtual,
)


async def create_listing(
    session: AsyncSession,
    user: User,
    product_code: str,
    quantity: int,
    price_per_unit: Decimal,
) -> dict:
    product = PRODUCTS.get(product_code)
    if product is None:
        raise GameError("Bunday mahsulot yo'q")
    if quantity <= 0 or price_per_unit <= 0:
        raise GameError("Miqdor va narx musbat bo'lishi kerak")

    headquarters = await get_headquarters(session, user)
    inventory = await get_inventory(session, headquarters.id, product_code)
    if inventory is None or inventory.quantity < quantity:
        available = 0 if inventory is None else inventory.quantity
        raise GameError(f"Zaxira yetarli emas: {available} dona")

    # Mahsulot e'lon vaqtida zaxiradan ajratib qo'yiladi.
    inventory.quantity -= quantity
    listing = MarketListing(
        seller_id=user.id,
        product_code=product_code,
        quantity=quantity,
        price_per_unit=virtual(price_per_unit),
        status="active",
    )
    session.add(listing)
    await add_transaction(
        session, user, TransactionKind.MARKET_LIST, Decimal("0.00"),
        f"Bozorga {product.name} × {quantity} qo'yildi",
    )
    await session.commit()
    await publish_event({
        "type": "market:new",
        "listing_id": listing.id,
        "product": product.name,
        "quantity": quantity,
    })
    return {"id": listing.id, "message": "Mahsulot bozorga qo'yildi"}


async def buy_listing(session: AsyncSession, user: User, listing_id: int) -> dict:
    listing = await session.get(MarketListing, listing_id)
    if listing is None or listing.status != "active":
        raise GameError("E'lon topilmadi yoki allaqachon sotilgan")
    if listing.seller_id == user.id:
        raise GameError("O'z mahsulotingizni sotib ololmaysiz")

    total = virtual(listing.price_per_unit * listing.quantity)
    if user.balance < total:
        raise GameError(f"Balans yetarli emas: {total:.2f} VD kerak")

    seller = await session.get(User, listing.seller_id)
    if seller is None:
        raise GameError("Sotuvchi topilmadi")

    product = PRODUCTS.get(listing.product_code)
    product_name = product.name if product else listing.product_code

    user.balance = virtual(user.balance - total)
    user.total_spent = virtual(user.total_spent + total)
    seller.balance = virtual(seller.balance + total)
    seller.total_earned = virtual(seller.total_earned + total)

    buyer_headquarters = await get_headquarters(session, user)
    buyer_inventory = await get_inventory(
        session, buyer_headquarters.id, listing.product_code, create=True
    )
    assert buyer_inventory is not None
    new_quantity = buyer_inventory.quantity + listing.quantity
    buyer_inventory.average_cost = virtual(
        (buyer_inventory.average_cost * buyer_inventory.quantity + total) / new_quantity
    )
    buyer_inventory.quantity = new_quantity

    listing.status = "sold"
    session.add(
        Trade(
            listing_id=listing.id,
            buyer_id=user.id,
            seller_id=seller.id,
            product_code=listing.product_code,
            quantity=listing.quantity,
            total=total,
        )
    )
    await add_transaction(
        session, user, TransactionKind.MARKET_BUY, -total,
        f"Bozordan {product_name} × {listing.quantity} sotib olindi",
    )
    await add_transaction(
        session, seller, TransactionKind.MARKET_SALE, total,
        f"Bozorda {product_name} × {listing.quantity} sotildi",
    )
    grant_experience(user, 4)
    grant_experience(seller, 4)
    await session.commit()

    await update_score(user.telegram_id, float(user.balance))
    await update_score(seller.telegram_id, float(seller.balance))
    await publish_event({
        "type": "market:sold",
        "listing_id": listing.id,
        "buyer_id": user.telegram_id,
        "seller_id": seller.telegram_id,
    })
    return {"message": f"{product_name} sotib olindi", "total": float(total)}


async def cancel_listing(session: AsyncSession, user: User, listing_id: int) -> dict:
    listing = await session.get(MarketListing, listing_id)
    if listing is None or listing.status != "active":
        raise GameError("E'lon topilmadi")
    if listing.seller_id != user.id:
        raise GameError("Faqat o'z e'loningizni bekor qilolaysiz")

    headquarters = await get_headquarters(session, user)
    inventory = await get_inventory(
        session, headquarters.id, listing.product_code, create=True
    )
    assert inventory is not None
    new_quantity = inventory.quantity + listing.quantity
    inventory.average_cost = virtual(
        (inventory.average_cost * inventory.quantity
         + listing.price_per_unit * listing.quantity) / new_quantity
    )
    inventory.quantity = new_quantity
    listing.status = "cancelled"

    product = PRODUCTS.get(listing.product_code)
    product_name = product.name if product else listing.product_code
    await add_transaction(
        session, user, TransactionKind.MARKET_CANCEL, Decimal("0.00"),
        f"Bozordagi {product_name} e'loni bekor qilindi",
    )
    await session.commit()
    await publish_event({"type": "market:cancelled", "listing_id": listing.id})
    return {"message": "E'lon bekor qilindi, mahsulot zaxiraga qaytdi"}
