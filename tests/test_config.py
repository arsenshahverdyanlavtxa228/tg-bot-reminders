import pytest

from bot.config import Settings


def test_requires_bot_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(Exception):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_rejects_unknown_tz(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "123:abc")
    monkeypatch.setenv("DEFAULT_TIMEZONE", "Nowhere/Nothing")
    with pytest.raises(Exception):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_accepts_valid_tz(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "123:abc")
    monkeypatch.setenv("DEFAULT_TIMEZONE", "Europe/Moscow")
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.default_timezone == "Europe/Moscow"
