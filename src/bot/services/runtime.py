"""Module-level refs so APScheduler jobs can reach the bot and the DB.

APScheduler invokes jobs by import path, so we can't pass Bot/SessionFactory
as arguments. We publish them here at startup and reach for them inside jobs.
"""

from aiogram import Bot

from bot.database import SessionFactory
from bot.services.i18n import I18n

_bot: Bot | None = None
_factory: SessionFactory | None = None
_i18n: I18n | None = None


def set_runtime(bot: Bot, factory: SessionFactory, i18n: I18n) -> None:
    global _bot, _factory, _i18n
    _bot = bot
    _factory = factory
    _i18n = i18n


def get_bot() -> Bot:
    if _bot is None:
        raise RuntimeError("runtime bot not initialized")
    return _bot


def get_factory() -> SessionFactory:
    if _factory is None:
        raise RuntimeError("runtime session factory not initialized")
    return _factory


def get_i18n() -> I18n:
    if _i18n is None:
        raise RuntimeError("runtime i18n not initialized")
    return _i18n
