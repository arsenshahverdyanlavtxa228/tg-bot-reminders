from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import and_, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Recurrence, Reminder, User


class Repository:
    """User-scoped data access."""

    def __init__(self, session: AsyncSession, user: User) -> None:
        self.session = session
        self.user = user

    @property
    def user_id(self) -> int:
        return self.user.id

    async def update_user(self, **fields: object) -> User:
        for key, value in fields.items():
            setattr(self.user, key, value)
        await self.session.flush()
        return self.user

    # ---------- Reminders ----------

    async def list_reminders(
        self, *, active_only: bool = True, offset: int = 0, limit: int = 10
    ) -> tuple[Sequence[Reminder], int]:
        conditions = [Reminder.user_id == self.user_id]
        if active_only:
            conditions.append(Reminder.is_active.is_(True))

        total = int(
            (
                await self.session.execute(
                    select(func.count()).select_from(Reminder).where(and_(*conditions))
                )
            ).scalar_one()
        )
        items = (
            (
                await self.session.execute(
                    select(Reminder)
                    .where(and_(*conditions))
                    .order_by(Reminder.is_active.desc(), Reminder.fire_at)
                    .offset(offset)
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )
        return items, total

    async def get_reminder(self, reminder_id: int) -> Reminder | None:
        result = await self.session.execute(
            select(Reminder).where(Reminder.id == reminder_id, Reminder.user_id == self.user_id)
        )
        return result.scalar_one_or_none()

    async def add_reminder(
        self,
        *,
        chat_id: int,
        text: str,
        fire_at: datetime,
        recurrence: Recurrence = Recurrence.NONE,
    ) -> Reminder:
        reminder = Reminder(
            user_id=self.user_id,
            chat_id=chat_id,
            text=text,
            fire_at=fire_at,
            recurrence=recurrence,
        )
        self.session.add(reminder)
        await self.session.flush()
        return reminder

    async def update_reminder(self, reminder_id: int, **fields: object) -> Reminder | None:
        reminder = await self.get_reminder(reminder_id)
        if reminder is None:
            return None
        for key, value in fields.items():
            setattr(reminder, key, value)
        await self.session.flush()
        return reminder

    async def cancel_reminder(self, reminder_id: int) -> Reminder | None:
        reminder = await self.get_reminder(reminder_id)
        if reminder is None:
            return None
        reminder.is_active = False
        reminder.completed_at = datetime.now()
        await self.session.flush()
        return reminder

    async def delete_reminder(self, reminder_id: int) -> None:
        await self.session.execute(
            delete(Reminder).where(Reminder.id == reminder_id, Reminder.user_id == self.user_id)
        )


async def ensure_user(
    session: AsyncSession, tg_user_id: int, default_locale: str, default_timezone: str
) -> User:
    result = await session.execute(select(User).where(User.tg_user_id == tg_user_id))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(tg_user_id=tg_user_id, locale=default_locale, timezone=default_timezone)
        session.add(user)
        await session.flush()
    return user
