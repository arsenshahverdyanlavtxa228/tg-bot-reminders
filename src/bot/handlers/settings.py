from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message, ReplyKeyboardRemove

from bot.database import Repository
from bot.handlers.common import is_cancel
from bot.handlers.menu import show_main_menu
from bot.keyboards import language_kb, settings_kb, timezones_kb
from bot.services import is_valid_timezone
from bot.services.i18n import Translator
from bot.states import TimezoneForm

router = Router(name="settings")


def _render_settings(t: Translator, tz: str) -> tuple[str, InlineKeyboardMarkup]:
    return t("settings-title"), settings_kb(t, tz)


@router.callback_query(F.data == "m:settings")
async def open_settings(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    if isinstance(cq.message, Message):
        text, kb = _render_settings(t, repo.user.timezone)
        await cq.message.edit_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)
    await cq.answer()


@router.callback_query(F.data == "s:lang")
async def open_language(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    if isinstance(cq.message, Message):
        await cq.message.edit_reply_markup(reply_markup=language_kb(t, repo.user.locale))
    await cq.answer()


@router.callback_query(F.data.in_({"s:lang:ru", "s:lang:en"}))
async def set_language(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    locale = (cq.data or "").split(":")[-1]
    await repo.update_user(locale=locale)
    await cq.answer(t("language-set"))
    if isinstance(cq.message, Message):
        text, kb = _render_settings(t, repo.user.timezone)
        await cq.message.edit_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)


@router.callback_query(F.data == "s:tz")
async def open_timezone(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    if isinstance(cq.message, Message):
        await cq.message.edit_text(
            t("settings-timezone-prompt"),
            reply_markup=timezones_kb(t, repo.user.timezone),
            parse_mode=ParseMode.HTML,
        )
    await cq.answer()


@router.callback_query(F.data.startswith("s:tz:"))
async def pick_timezone(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    tz = (cq.data or "").split(":", 2)[-1]
    if not is_valid_timezone(tz):
        await cq.answer(t("error-invalid-tz"), show_alert=True)
        return
    await repo.update_user(timezone=tz)
    await cq.answer(t("settings-timezone-saved", tz=tz))
    if isinstance(cq.message, Message):
        text, kb = _render_settings(t, tz)
        await cq.message.edit_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)


# Allow typing a custom IANA name after "s:tz" menu — but only if user explicitly
# entered tz-input mode. For v0.1 the picker is enough; keep this hook for future.


@router.message(TimezoneForm.value, F.text)
async def got_timezone_text(
    message: Message, state: FSMContext, repo: Repository, t: Translator
) -> None:
    if is_cancel(message.text, t):
        await state.clear()
        await message.answer(t("cancel"), reply_markup=ReplyKeyboardRemove())
        await show_main_menu(message, t)
        return
    tz = (message.text or "").strip()
    if not is_valid_timezone(tz):
        await message.answer(t("error-invalid-tz"), parse_mode=ParseMode.HTML)
        return
    await repo.update_user(timezone=tz)
    await state.clear()
    await message.answer(
        t("settings-timezone-saved", tz=tz),
        reply_markup=ReplyKeyboardRemove(),
        parse_mode=ParseMode.HTML,
    )
    await show_main_menu(message, t)
