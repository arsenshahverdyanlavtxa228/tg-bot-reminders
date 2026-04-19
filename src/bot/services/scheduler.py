from datetime import datetime
from zoneinfo import ZoneInfo

import structlog
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from bot.database import Recurrence, Reminder, SessionFactory, User
from bot.services import runtime
from bot.services.timezones import format_local, next_occurrence

log = structlog.get_logger("scheduler")

JOB_ID_PREFIX = "rem_"


def _job_id(reminder_id: int) -> str:
    return f"{JOB_ID_PREFIX}{reminder_id}"


class ReminderScheduler:
    """Thin wrapper around AsyncIOScheduler with rehydrate + per-reminder helpers."""

    def __init__(self) -> None:
        self._scheduler = AsyncIOScheduler(timezone=ZoneInfo("UTC"))

    def start(self) -> None:
        if not self._scheduler.running:
            self._scheduler.start()

    def shutdown(self) -> None:
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)

    def schedule(self, reminder: Reminder) -> None:
        self._scheduler.add_job(
            fire_reminder,
            trigger="date",
            run_date=reminder.fire_at.replace(tzinfo=ZoneInfo("UTC")),
            args=[reminder.id],
            id=_job_id(reminder.id),
            replace_existing=True,
            misfire_grace_time=300,
        )

    def cancel(self, reminder_id: int) -> None:
        self._scheduler.remove_job(_job_id(reminder_id), jobstore=None)

    def try_cancel(self, reminder_id: int) -> bool:
        try:
            self.cancel(reminder_id)
        except Exception:
            return False
        return True

    async def rehydrate(self, factory: SessionFactory) -> int:
        """Re-schedule all active reminders from DB. Called at startup."""
        async with factory.session() as session:
            result = await session.execute(select(Reminder).where(Reminder.is_active.is_(True)))
            reminders = result.scalars().all()
        for r in reminders:
            self.schedule(r)
        log.info("scheduler.rehydrated", count=len(reminders))
        return len(reminders)


async def fire_reminder(reminder_id: int) -> None:
    """Scheduled job: send a reminder, then mark done or reschedule."""
    factory = runtime.get_factory()
    bot = runtime.get_bot()
    i18n = runtime.get_i18n()

    async with factory.session() as session:
        reminder = await session.get(Reminder, reminder_id)
        if reminder is None or not reminder.is_active:
            return
        user = await session.get(User, reminder.user_id)
        if user is None:
            return

        t = i18n.get(user.locale)
        text = t("fired", text=reminder.text).replace("\\n", "\n")
        from bot.keyboards.common import snooze_kb

        try:
            await bot.send_message(
                reminder.chat_id,
                text,
                reply_markup=snooze_kb(t, reminder_id=reminder.id),
                parse_mode=ParseMode.HTML,
            )
        except Exception as exc:
            log.error("fire.send_failed", reminder_id=reminder_id, error=str(exc))
            # Even if sending failed, don't retry forever — advance the reminder.

        if reminder.recurrence is Recurrence.NONE:
            reminder.is_active = False
            reminder.completed_at = datetime.utcnow()
            await session.commit()
            return

        next_at = next_occurrence(reminder.fire_at, reminder.recurrence)
        if next_at is None:
            reminder.is_active = False
            reminder.completed_at = datetime.utcnow()
            await session.commit()
            return
        reminder.fire_at = next_at
        await session.commit()

    # Re-schedule outside the db session so we don't hold locks.
    scheduler = _active_scheduler
    if scheduler is not None:
        async with factory.session() as s2:
            refreshed = await s2.get(Reminder, reminder_id)
            if refreshed is not None and refreshed.is_active:
                scheduler.schedule(refreshed)
                log.info(
                    "fire.rescheduled",
                    reminder_id=reminder_id,
                    next_at=format_local(refreshed.fire_at, user.timezone),
                )


_active_scheduler: ReminderScheduler | None = None


def set_active_scheduler(scheduler: ReminderScheduler | None) -> None:
    global _active_scheduler
    _active_scheduler = scheduler
