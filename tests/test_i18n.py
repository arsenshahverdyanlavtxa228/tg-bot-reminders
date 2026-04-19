from bot.services.i18n import I18n


def test_locales(i18n: I18n) -> None:
    assert set(i18n.available) == {"ru", "en"}


def test_interpolation(i18n: I18n) -> None:
    en = i18n.get("en")
    text = en("new-saved", when="2026-05-01 18:00", tz="UTC")
    assert "2026-05-01" in text and "UTC" in text
