from datetime import datetime

from bot.database import Recurrence
from bot.services.timezones import (
    format_local,
    is_valid_timezone,
    next_occurrence,
    to_utc,
)


def test_is_valid_timezone() -> None:
    assert is_valid_timezone("Europe/Moscow")
    assert is_valid_timezone("UTC")
    assert not is_valid_timezone("")
    assert not is_valid_timezone("Nowhere/Nothing")


def test_to_utc_roundtrip() -> None:
    local = datetime(2026, 4, 19, 15, 0)  # 15:00 Moscow
    utc = to_utc(local, "Europe/Moscow")
    assert utc == datetime(2026, 4, 19, 12, 0)  # UTC+3 in April


def test_format_local() -> None:
    utc = datetime(2026, 4, 19, 12, 0)
    assert format_local(utc, "Europe/Moscow") == "2026-04-19 15:00"
    assert format_local(utc, "UTC") == "2026-04-19 12:00"


def test_next_occurrence_none() -> None:
    assert next_occurrence(datetime(2026, 4, 19, 12, 0), Recurrence.NONE) is None


def test_next_occurrence_daily() -> None:
    assert next_occurrence(datetime(2026, 4, 19, 12, 0), Recurrence.DAILY) == datetime(
        2026, 4, 20, 12, 0
    )


def test_next_occurrence_weekly() -> None:
    assert next_occurrence(datetime(2026, 4, 19, 12, 0), Recurrence.WEEKLY) == datetime(
        2026, 4, 26, 12, 0
    )


def test_next_occurrence_monthly_clamped() -> None:
    # Jan 31 → Feb 28 (non-leap) or Feb 29 (leap).
    next_at = next_occurrence(datetime(2027, 1, 31, 10, 0), Recurrence.MONTHLY)
    assert next_at == datetime(2027, 2, 28, 10, 0)
