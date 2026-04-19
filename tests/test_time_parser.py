from datetime import datetime

from bot.services.time_parser import parse_when


def test_relative_minutes() -> None:
    now = datetime(2026, 4, 19, 10, 0)
    parsed = parse_when("+5m", tz_name="UTC", now=now)
    assert parsed is not None
    assert parsed.utc == datetime(2026, 4, 19, 10, 5)


def test_relative_without_plus() -> None:
    now = datetime(2026, 4, 19, 10, 0)
    parsed = parse_when("2h", tz_name="UTC", now=now)
    assert parsed is not None
    assert parsed.utc == datetime(2026, 4, 19, 12, 0)


def test_relative_days() -> None:
    now = datetime(2026, 4, 19, 10, 0)
    parsed = parse_when("+1d", tz_name="UTC", now=now)
    assert parsed is not None
    assert parsed.utc == datetime(2026, 4, 20, 10, 0)


def test_hhmm_today() -> None:
    now = datetime(2026, 4, 19, 10, 0)
    parsed = parse_when("18:30", tz_name="UTC", now=now)
    assert parsed is not None
    assert parsed.local == datetime(2026, 4, 19, 18, 30)


def test_hhmm_rolls_to_tomorrow() -> None:
    now = datetime(2026, 4, 19, 18, 0)
    parsed = parse_when("09:00", tz_name="UTC", now=now)
    assert parsed is not None
    assert parsed.local == datetime(2026, 4, 20, 9, 0)


def test_absolute_datetime() -> None:
    now = datetime(2026, 4, 19, 10, 0)
    parsed = parse_when("2026-05-01 18:00", tz_name="UTC", now=now)
    assert parsed is not None
    assert parsed.local == datetime(2026, 5, 1, 18, 0)


def test_rejects_past_absolute() -> None:
    now = datetime(2026, 4, 19, 10, 0)
    assert parse_when("2026-01-01 08:00", tz_name="UTC", now=now) is None


def test_tz_conversion() -> None:
    # If user types 12:00 in Europe/Moscow (UTC+3), UTC should be 09:00.
    now_utc = datetime(2026, 4, 19, 6, 0)  # 09:00 MSK
    parsed = parse_when("12:00", tz_name="Europe/Moscow", now=now_utc)
    assert parsed is not None
    assert parsed.local == datetime(2026, 4, 19, 12, 0)
    assert parsed.utc == datetime(2026, 4, 19, 9, 0)


def test_rejects_gibberish() -> None:
    assert parse_when("tomorrow maybe", tz_name="UTC") is None
    assert parse_when("", tz_name="UTC") is None
    assert parse_when("25:99", tz_name="UTC") is None
