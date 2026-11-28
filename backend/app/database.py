"""Async SQLAlchemy ulanishi va sessiya fabrikasi."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    """Barcha ma'lumotlar bazasi modellarining asosiy klassi."""


# SQLite mahalliy sinov uchun ishlatilganda pre_ping va ulanish hovuzi sozlamalari
# aiosqlite bilan mos kelmaydi, shuning uchun ular faqat PostgreSQL uchun yoqiladi.
_is_sqlite = settings.database_url.startswith("sqlite")

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=not _is_sqlite,
    **({} if _is_sqlite else {"pool_size": 10, "max_overflow": 20}),
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: so'rov uchun alohida DB sessiyasi."""
    async with SessionLocal() as session:
        yield session


async def init_db() -> None:
    """Jadvallarni yaratadi (MVP uchun; keyinroq Alembic migratsiyalari)."""
    # Modellar ro'yxatdan o'tishi uchun import qilinadi.
    from app import models  # noqa: F401

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
