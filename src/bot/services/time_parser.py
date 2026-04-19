import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

_RELATIVE_RE = re.compile(r"^\+?\s*(\d+)\s*([mhd])$", re.IGNORECASE)
_HHMM_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
_DATE_RE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")
_DATETIME_RE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{2})$")


@dataclass(frozen=True, slots=True)
class ParsedTime:
    """Result of parsing a user-entered fire time.

    ``utc`` is the naive-UTC timestamp we schedule at.
    ``local`` is the same moment in the user's timezone (naive), for display.
    """

    utc: datetime
    local: datetime


def parse_when(text: str, *, tz_name: str, now: datetime | None = None) -> ParsedTime | None:
    """Parse a user-entered time. Returns None if the string doesn't match any format.

    Accepted formats:
      - ``+5m``, ``+2h``, ``+1d`` (or without the plus): relative to now.
      - ``HH:MM``: today at this time in ``tz_name``; if already past, tomorrow.
      - ``YYYY-MM-DD``: that calendar day at 09:00 local.
      - ``YYYY-MM-DD HH:MM``: absolute local time.
    """
    raw = text.strip().lower().replace(" в ", " ").replace(" at ", " ")
    tz = ZoneInfo(tz_name)
    now_utc = now or datetime.utcnow()
    now_local = now_utc.replace(tzinfo=ZoneInfo("UTC")).astimezone(tz).replace(tzinfo=None)

    match = _RELATIVE_RE.match(raw)
    if match:
        amount = int(match.group(1))
        unit = match.group(2).lower()
        delta = {
            "m": timedelta(minutes=amount),
            "h": timedelta(hours=amount),
            "d": timedelta(days=amount),
        }[unit]
        if delta <= timedelta(0):
            return None
        local = now_local + delta
        return _to_parsed(local, tz)

    match = _HHMM_RE.match(raw)
    if match:
        hour, minute = int(match.group(1)), int(match.group(2))
        if not (0 <= hour < 24 and 0 <= minute < 60):
            return None
        local = now_local.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if local <= now_local:
            local += timedelta(days=1)
        return _to_parsed(local, tz)

    match = _DATE_RE.match(raw)
    if match:
        year, month, day = (int(g) for g in match.groups())
        try:
            local = datetime(year, month, day, 9, 0)
        except ValueError:
            return None
        if local <= now_local:
            return None
        return _to_parsed(local, tz)

    match = _DATETIME_RE.match(raw)
    if match:
        year, month, day, hour, minute = (int(g) for g in match.groups())
        try:
            local = datetime(year, month, day, hour, minute)
        except ValueError:
            return None
        if local <= now_local:
            return None
        return _to_parsed(local, tz)

    return None


def _to_parsed(local_naive: datetime, tz: ZoneInfo) -> ParsedTime:
    aware_local = local_naive.replace(tzinfo=tz)
    utc_naive = aware_local.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
    return ParsedTime(utc=utc_naive, local=local_naive)
