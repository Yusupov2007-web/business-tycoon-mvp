"""Mahsulotlar katalogini ma'lumotlar bazasiga yuklaydi."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.game import CatalogItem, PRODUCTS


async def seed_catalog(session: AsyncSession) -> None:
    existing_rows = (await session.execute(select(CatalogItem))).scalars().all()
    existing = {item.code for item in existing_rows}
    for product in PRODUCTS.values():
        if product.code in existing:
            continue
        session.add(
            CatalogItem(
                code=product.code,
                name=product.name,
                category=product.category,
                emoji=product.emoji,
                unlock_level=product.unlock_level,
                wholesale_price=product.wholesale,
                retail_price=product.retail,
                demand_weight=product.weight,
            )
        )
    await session.commit()
