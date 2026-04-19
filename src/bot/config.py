from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Locale = Literal["ru", "en"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    bot_token: SecretStr = Field(..., description="Telegram bot token from @BotFather")

    database_url: str = Field(default="sqlite+aiosqlite:///./data/bot.db")
    default_locale: Locale = Field(default="ru")
    default_timezone: str = Field(default="UTC")
    log_level: str = Field(default="INFO")
    drop_pending_updates: bool = Field(default=False)
    scheduler_tick_seconds: int = Field(default=5, ge=1, le=60)

    @field_validator("default_timezone")
    @classmethod
    def _validate_tz(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"unknown timezone: {value!r}") from exc
        return value

    def ensure_dirs(self) -> None:
        if self.database_url.startswith("sqlite"):
            db_path = self.database_url.split("///", 1)[-1]
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)


def load_settings() -> Settings:
    settings = Settings()
    settings.ensure_dirs()
    return settings
