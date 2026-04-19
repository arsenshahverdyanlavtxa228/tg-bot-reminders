from aiogram import Dispatcher

from bot.handlers import list_reminders, menu, new_reminder, settings, snooze, view


def register_all(dp: Dispatcher) -> None:
    dp.include_router(menu.router)
    dp.include_router(new_reminder.router)
    dp.include_router(list_reminders.router)
    dp.include_router(view.router)
    dp.include_router(snooze.router)
    dp.include_router(settings.router)


__all__ = ["register_all"]
