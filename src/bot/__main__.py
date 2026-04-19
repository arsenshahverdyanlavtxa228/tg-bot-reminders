import asyncio
import contextlib
import logging
from pathlib import Path

import structlog
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import load_settings
from bot.database import create_engine_and_session, init_models
from bot.handlers import register_all
from bot.middlewares import DBUserMiddleware, I18nMiddleware
from bot.services import ReminderScheduler, set_active_scheduler
from bot.services.i18n import I18n
from bot.services.runtime import set_runtime


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, level.upper(), logging.INFO)
        ),
    )


async def amain() -> None:
    settings = load_settings()
    configure_logging(settings.log_level)
    log = structlog.get_logger("bot")

    session_factory = create_engine_and_session(settings.database_url)
    await init_models(session_factory.engine)

    locales_dir = Path(__file__).parent / "locales"
    i18n = I18n(locales_dir, default_locale=settings.default_locale)

    bot = Bot(
        token=settings.bot_token.get_secret_value(),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    set_runtime(bot, session_factory, i18n)

    scheduler = ReminderScheduler()
    set_active_scheduler(scheduler)

    dp = Dispatcher(storage=MemoryStorage())
    dp.update.middleware(
        DBUserMiddleware(session_factory, settings.default_locale, settings.default_timezone)
    )
    dp.update.middleware(I18nMiddleware(i18n))
    dp["scheduler"] = scheduler

    register_all(dp)

    scheduler.start()
    await scheduler.rehydrate(session_factory)

    log.info("bot.starting")
    try:
        await bot.delete_webhook(drop_pending_updates=settings.drop_pending_updates)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        scheduler.shutdown()
        set_active_scheduler(None)
        await bot.session.close()
        await session_factory.dispose()


def main() -> None:
    with contextlib.suppress(KeyboardInterrupt, SystemExit):
        asyncio.run(amain())


if __name__ == "__main__":
    main()
