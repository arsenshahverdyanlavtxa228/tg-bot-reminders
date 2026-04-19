from datetime import datetime, timedelta

import pytest

from bot.database import Recurrence, Repository


@pytest.mark.asyncio
async def test_user_bootstrapped(repo: Repository) -> None:
    assert repo.user.tg_user_id == 1
    assert repo.user.locale == "ru"
    assert repo.user.timezone == "UTC"


@pytest.mark.asyncio
async def test_add_and_list(repo: Repository) -> None:
    fire_at = datetime.utcnow() + timedelta(hours=1)
    reminder = await repo.add_reminder(
        chat_id=42, text="lunch", fire_at=fire_at, recurrence=Recurrence.DAILY
    )
    assert reminder.id is not None
    items, total = await repo.list_reminders()
    assert total == 1 and len(items) == 1
    assert items[0].text == "lunch"
    assert items[0].recurrence is Recurrence.DAILY


@pytest.mark.asyncio
async def test_cancel_makes_inactive(repo: Repository) -> None:
    r = await repo.add_reminder(
        chat_id=42, text="x", fire_at=datetime.utcnow() + timedelta(hours=1)
    )
    cancelled = await repo.cancel_reminder(r.id)
    assert cancelled is not None and cancelled.is_active is False
    _, total = await repo.list_reminders(active_only=True)
    assert total == 0


@pytest.mark.asyncio
async def test_update_and_delete(repo: Repository) -> None:
    r = await repo.add_reminder(
        chat_id=42, text="x", fire_at=datetime.utcnow() + timedelta(hours=1)
    )
    updated = await repo.update_reminder(r.id, text="y")
    assert updated is not None and updated.text == "y"
    await repo.delete_reminder(r.id)
    assert await repo.get_reminder(r.id) is None


@pytest.mark.asyncio
async def test_update_user(repo: Repository) -> None:
    await repo.update_user(locale="en", timezone="Europe/Moscow")
    assert repo.user.locale == "en"
    assert repo.user.timezone == "Europe/Moscow"
