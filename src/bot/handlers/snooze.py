import contextlib
from datetime import datetime, timedelta

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from bot.database import Recurrence, Repository
from bot.services import ReminderScheduler, format_local
from bot.services.i18n import Translator

router = Router(name="snooze")

_DELTAS: dict[str, timedelta] = {
    "10m": timedelta(minutes=10),
    "1h": timedelta(hours=1),
    "1d": timedelta(days=1),
}


@router.callback_query(F.data.startswith("sn:"))
async def snooze(
    cq: CallbackQuery, repo: Repository, t: Translator, scheduler: ReminderScheduler
) -> None:
    parts = (cq.data or "").split(":")
    if len(parts) != 3 or parts[1] not in _DELTAS:
        await cq.answer()
        return
    delta = _DELTAS[parts[1]]
    reminder_id = int(parts[2])

    reminder = await repo.get_reminder(reminder_id)
    if reminder is None:
        await cq.answer()
        return

    new_fire_at = datetime.utcnow() + delta
    updated = await repo.update_reminder(
        reminder_id,
        fire_at=new_fire_at,
        is_active=True,
        completed_at=None,
    )
    if updated is None:
        await cq.answer()
        return

    # Re-hydrate the reminder row so the scheduler sees fresh values.
    if updated.recurrence is Recurrence.NONE:
        scheduler.schedule(updated)
    else:
        scheduler.schedule(
            updated
        )  # shift the next fire; the recurrence logic advances after it fires
    when_local = format_local(new_fire_at, repo.user.timezone)
    await cq.answer(t("snoozed", when=when_local))
    if isinstance(cq.message, Message):
        with contextlib.suppress(Exception):
            await cq.message.edit_reply_markup(reply_markup=None)
