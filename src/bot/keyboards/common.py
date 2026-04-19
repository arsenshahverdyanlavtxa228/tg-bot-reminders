from collections.abc import Sequence

from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from bot.database.models import Recurrence, Reminder
from bot.services.i18n import Translator
from bot.services.timezones import POPULAR_TIMEZONES


def main_menu_kb(t: Translator) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("menu-new"), callback_data="m:new")
    b.button(text=t("menu-list"), callback_data="m:list")
    b.button(text=t("menu-settings"), callback_data="m:settings")
    b.adjust(2, 1)
    return b.as_markup()


def recurrence_kb(t: Translator) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("recurrence-none"), callback_data="r:once")
    b.button(text=t("recurrence-daily"), callback_data="r:daily")
    b.button(text=t("recurrence-weekly"), callback_data="r:weekly")
    b.button(text=t("recurrence-monthly"), callback_data="r:monthly")
    b.button(text=t("cancel"), callback_data="r:cancel")
    b.adjust(2, 2, 1)
    return b.as_markup()


def list_kb(
    t: Translator,
    reminders: Sequence[Reminder],
    tz_format: Sequence[str],
    *,
    page: int,
    pages: int,
) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for r, when_str in zip(reminders, tz_format, strict=True):
        icon = "🔁" if r.recurrence is not Recurrence.NONE else "🔹"
        b.button(
            text=f"{icon} {when_str} · {r.text[:40]}",
            callback_data=f"rv:{r.id}",
        )
    if pages > 1:
        if page > 1:
            b.button(text="⬅️", callback_data=f"lp:{page - 1}")
        b.button(text=f"{page}/{pages}", callback_data="lp:noop")
        if page < pages:
            b.button(text="➡️", callback_data=f"lp:{page + 1}")
    b.button(text=t("menu-new"), callback_data="m:new")
    b.button(text=t("back"), callback_data="m:main")
    sizes: list[int] = [1] * len(reminders)
    if pages > 1:
        row = (1 if page > 1 else 0) + 1 + (1 if page < pages else 0)
        sizes.append(row)
    sizes.extend([1, 1])
    b.adjust(*sizes)
    return b.as_markup()


def reminder_view_kb(t: Translator, reminder: Reminder) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if reminder.is_active:
        b.button(text=t("btn-cancel-reminder"), callback_data=f"rc:{reminder.id}")
    b.button(text=t("btn-delete"), callback_data=f"rd:{reminder.id}")
    b.button(text=t("back"), callback_data="m:list")
    b.adjust(1)
    return b.as_markup()


def snooze_kb(t: Translator, reminder_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("btn-snooze-10m"), callback_data=f"sn:10m:{reminder_id}")
    b.button(text=t("btn-snooze-1h"), callback_data=f"sn:1h:{reminder_id}")
    b.button(text=t("btn-snooze-1d"), callback_data=f"sn:1d:{reminder_id}")
    b.adjust(3)
    return b.as_markup()


def settings_kb(t: Translator, tz: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("settings-language"), callback_data="s:lang")
    b.button(text=t("settings-timezone", tz=tz), callback_data="s:tz")
    b.button(text=t("back"), callback_data="m:main")
    b.adjust(1)
    return b.as_markup()


def language_kb(t: Translator, current: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(
        text=("• " if current == "ru" else "") + t("language-ru"),
        callback_data="s:lang:ru",
    )
    b.button(
        text=("• " if current == "en" else "") + t("language-en"),
        callback_data="s:lang:en",
    )
    b.button(text=t("back"), callback_data="m:settings")
    b.adjust(2, 1)
    return b.as_markup()


def timezones_kb(t: Translator, current: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for tz in POPULAR_TIMEZONES:
        prefix = "• " if tz == current else ""
        b.button(text=f"{prefix}{tz}", callback_data=f"s:tz:{tz}")
    b.button(text=t("back"), callback_data="m:settings")
    sizes = [2] * (len(POPULAR_TIMEZONES) // 2) + ([1] if len(POPULAR_TIMEZONES) % 2 else []) + [1]
    b.adjust(*sizes)
    return b.as_markup()


def cancel_kb(t: Translator) -> ReplyKeyboardMarkup:
    b = ReplyKeyboardBuilder()
    b.button(text=t("cancel"))
    return b.as_markup(resize_keyboard=True, one_time_keyboard=True)
