from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.types import CallbackQuery, Message

from bot.database import Recurrence, Repository
from bot.handlers.common import recurrence_label
from bot.keyboards import reminder_view_kb
from bot.services import ReminderScheduler, format_local
from bot.services.i18n import Translator

router = Router(name="view_reminder")


def _format_view(reminder, repo_user, t: Translator) -> str:  # type: ignore[no-untyped-def]
    icon = "🔁" if reminder.recurrence is not Recurrence.NONE else "🔹"
    when = format_local(reminder.fire_at, repo_user.timezone)
    body = t("view-text", icon=icon, when=when, tz=repo_user.timezone, text=reminder.text).replace(
        "\\n", "\n"
    )
    if reminder.recurrence is not Recurrence.NONE:
        body += "\n\n" + t(
            "view-recurrence", recurrence=recurrence_label(reminder.recurrence.value, t)
        )
    return body


@router.callback_query(F.data.startswith("rv:"))
async def view_reminder(cq: CallbackQuery, repo: Repository, t: Translator) -> None:
    reminder_id = int((cq.data or "").split(":")[-1])
    reminder = await repo.get_reminder(reminder_id)
    if reminder is None or not isinstance(cq.message, Message):
        await cq.answer()
        return
    await cq.message.edit_text(
        _format_view(reminder, repo.user, t),
        reply_markup=reminder_view_kb(t, reminder),
        parse_mode=ParseMode.HTML,
    )
    await cq.answer()


@router.callback_query(F.data.startswith("rc:"))
async def cancel_reminder(
    cq: CallbackQuery, repo: Repository, t: Translator, scheduler: ReminderScheduler
) -> None:
    reminder_id = int((cq.data or "").split(":")[-1])
    reminder = await repo.cancel_reminder(reminder_id)
    scheduler.try_cancel(reminder_id)
    if reminder is None or not isinstance(cq.message, Message):
        await cq.answer()
        return
    await cq.answer(t("cancelled"))
    await cq.message.edit_text(
        _format_view(reminder, repo.user, t),
        reply_markup=reminder_view_kb(t, reminder),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("rd:"))
async def delete_reminder(
    cq: CallbackQuery, repo: Repository, t: Translator, scheduler: ReminderScheduler
) -> None:
    reminder_id = int((cq.data or "").split(":")[-1])
    scheduler.try_cancel(reminder_id)
    await repo.delete_reminder(reminder_id)
    await cq.answer(t("deleted"))
    if isinstance(cq.message, Message):
        # Jump back to the list view.
        from bot.handlers.list_reminders import _render

        await _render(cq.message, repo, t, page=1)
