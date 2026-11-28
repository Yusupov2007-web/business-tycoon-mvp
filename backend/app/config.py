"""Loyiha sozlamalari: barcha qiymatlar .env faylidan o'qiladi."""

import os
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Umumiy
    app_name: str = "Business Tycoon"
    environment: str = "development"
    debug: bool = True
    dev_mode: bool = False

    # Telegram
    bot_token: str = ""
    # Render kabi platformalar RENDER_EXTERNAL_URL ni o'zi beradi.
    webapp_url: str = Field(
        default_factory=lambda: os.getenv("RENDER_EXTERNAL_URL", "http://localhost:5173/")
    )
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    init_data_max_age: int = 86400  # 24 soat

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "tycoon"
    postgres_password: str = "tycoon"
    postgres_db: str = "tycoon"
    # Sinovlar/mahalliy ish uchun ixtiyoriy ulanish satri (masalan SQLite).
    db_url_override: str | None = None

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    # O'yin iqtisodiyoti
    tick_seconds: int = 30
    starting_balance: float = 10000.0

    @property
    def database_url(self) -> str:
        if self.db_url_override:
            return self.db_url_override
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def bot_configured(self) -> bool:
        return bool(self.bot_token) and ":" in self.bot_token


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
