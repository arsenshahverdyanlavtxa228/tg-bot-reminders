from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from bot.database.models import Recurrence

POPULAR_TIMEZONES: tuple[str, ...] = (
    "UTC",
    "Europe/London",
    "Europe/Moscow",
    "Europe/Berlin",
    "Europe/Istanbul",
    "Asia/Tbilisi",
    "Asia/Dubai",
    "Asia/Yerevan",
    "Asia/Baku",
    "Asia/Tokyo",
    "Asia/Shanghai",
    "Australia/Sydney",
    "America/New_York",
    "America/Los_Angeles",
    "America/Sao_Paulo",
)


def is_valid_timezone(name: str) -> bool:
    if not name:
        return False
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        return False
    return True


def to_utc(local_naive: datetime, tz_name: str) -> datetime:
    """Treat ``local_naive`` as wall-clock in ``tz_name``, return naive UTC datetime."""
    tz = ZoneInfo(tz_name)
    aware = local_naive.replace(tzinfo=tz)
    return aware.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)


def format_local(utc_naive: datetime, tz_name: str, fmt: str = "%Y-%m-%d %H:%M") -> str:
    """Convert a naive-UTC datetime into the user's local wall-clock string."""
    tz = ZoneInfo(tz_name)
    aware = utc_naive.replace(tzinfo=ZoneInfo("UTC"))
    return aware.astimezone(tz).strftime(fmt)


def next_occurrence(current_utc: datetime, recurrence: Recurrence) -> datetime | None:
    """Return the next UTC fire time after ``current_utc``, or None for one-shot."""
    if recurrence is Recurrence.NONE:
        return None
    if recurrence is Recurrence.DAILY:
        return current_utc + timedelta(days=1)
    if recurrence is Recurrence.WEEKLY:
        return current_utc + timedelta(weeks=1)
    if recurrence is Recurrence.MONTHLY:
        # Calendar-aware +1 month (keeps the same day-of-month if it exists;
        # otherwise falls back to the last day of the next month).
        year = current_utc.year + (1 if current_utc.month == 12 else 0)
        month = 1 if current_utc.month == 12 else current_utc.month + 1
        day = current_utc.day
        while True:
            try:
                return current_utc.replace(year=year, month=month, day=day)
            except ValueError:
                day -= 1
                if day < 1:
                    return current_utc + timedelta(days=30)
    return None
