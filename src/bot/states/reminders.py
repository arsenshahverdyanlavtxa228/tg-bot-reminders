from aiogram.fsm.state import State, StatesGroup


class NewReminder(StatesGroup):
    text = State()
    when = State()
    recurrence = State()


class TimezoneForm(StatesGroup):
    value = State()
