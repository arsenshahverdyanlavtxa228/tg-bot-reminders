from bot.services.i18n import Translator

_CANCEL_TEXTS = frozenset({"✖️ Отмена", "✖️ Cancel"})


def is_cancel(text: str | None, t: Translator) -> bool:
    if not text:
        return False
    stripped = text.strip()
    return stripped == t("cancel") or stripped in _CANCEL_TEXTS


def recurrence_label(recurrence_value: str, t: Translator) -> str:
    return {
        "none": t("recurrence-none"),
        "daily": t("recurrence-daily"),
        "weekly": t("recurrence-weekly"),
        "monthly": t("recurrence-monthly"),
    }.get(recurrence_value, recurrence_value)
