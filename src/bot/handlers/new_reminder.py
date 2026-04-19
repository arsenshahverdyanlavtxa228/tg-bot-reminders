from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from bot.database import Recurrence, Repository
from bot.handlers.common import is_cancel
from bot.handlers.menu import show_main_menu
from bot.keyboards import cancel_kb, recurrence_kb
from bot.services import ReminderScheduler, format_local, parse_when
from bot.services.i18n import Translator
from bot.states import NewReminder

router = Router(name="new_reminder")

MAX_TEXT = 1024


async def _cancel(message: Message, state: FSMContext, t: Translator) -> None:
    await state.clear()
    await message.answer(t("cancel"), reply_markup=ReplyKeyboardRemove())
    await show_main_menu(message, t)


@router.callback_query(F.data == "m:new")
async def start_new(cq: CallbackQuery, state: FSMContext, t: Translator) -> None:
    await state.set_state(NewReminder.text)
    if isinstance(cq.message, Message):
        await cq.message.answer(t("new-text"), reply_markup=cancel_kb(t))
    await cq.answer()


@router.message(NewReminder.text, F.text)
async def got_text(message: Message, state: FSMContext, t: Translator) -> None:
    if is_cancel(message.text, t):
        await _cancel(message, state, t)
        return
    text = (message.text or "").strip()
    if not text:
        await message.answer(t("error-empty"))
        return
    if len(text) > MAX_TEXT:
        await message.answer(t("error-too-long"))
        return
    await state.update_data(text=text)
    await state.set_state(NewReminder.when)
    await message.answer(t("new-when"), reply_markup=cancel_kb(t), parse_mode=ParseMode.HTML)


@router.message(NewReminder.when, F.text)
async def got_when(message: Message, state: FSMContext, repo: Repository, t: Translator) -> None:
    if is_cancel(message.text, t):
        await _cancel(message, state, t)
        return
    parsed = parse_when(message.text or "", tz_name=repo.user.timezone)
    if parsed is None:
        await message.answer(t("error-parse-time"), parse_mode=ParseMode.HTML)
        return
    await state.update_data(
        fire_at_utc=parsed.utc.isoformat(), fire_at_local=parsed.local.isoformat()
    )
    await state.set_state(NewReminder.recurrence)
    await message.answer(t("new-recurrence"), reply_markup=ReplyKeyboardRemove())
    await message.answer(t("new-recurrence"), reply_markup=recurrence_kb(t))


@router.callback_query(NewReminder.recurrence, F.data.startswith("r:"))
async def got_recurrence(
    cq: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    t: Translator,
    scheduler: ReminderScheduler,
) -> None:
    choice = (cq.data or "").split(":", 1)[-1]
    if choice == "cancel":
        if isinstance(cq.message, Message):
            await _cancel(cq.message, state, t)
        await cq.answer()
        return

    mapping = {
        "once": Recurrence.NONE,
        "daily": Recurrence.DAILY,
        "weekly": Recurrence.WEEKLY,
        "monthly": Recurrence.MONTHLY,
    }
    if choice not in mapping:
        await cq.answer()
        return

    data = await state.get_data()
    from datetime import datetime

    fire_at_utc = datetime.fromisoformat(str(data["fire_at_utc"]))

    chat_id = cq.message.chat.id if isinstance(cq.message, Message) else repo.user.tg_user_id
    reminder = await repo.add_reminder(
        chat_id=chat_id,
        text=str(data["text"]),
        fire_at=fire_at_utc,
        recurrence=mapping[choice],
    )
    scheduler.schedule(reminder)
    await state.clear()

    when_local = format_local(fire_at_utc, repo.user.timezone)
    if isinstance(cq.message, Message):
        await cq.message.edit_text(
            t("new-saved", when=when_local, tz=repo.user.timezone),
            parse_mode=ParseMode.HTML,
        )
        await show_main_menu(cq.message, t)
    await cq.answer()
