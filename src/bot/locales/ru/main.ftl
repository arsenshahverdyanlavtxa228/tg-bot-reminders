## Menu
start-welcome =
    ⏰ <b>Напоминалка</b>

    Создавай напоминания — я пришлю в нужный момент.
    Можно повторы, сноуз, своя таймзона.
menu-new = ➕ Новое напоминание
menu-list = 📋 Мои напоминания
menu-settings = ⚙️ Настройки

back = ⬅️ Назад
cancel = ✖️ Отмена
skip = ⏭ Пропустить

## New reminder
new-text = Что напомнить? Введи текст.
new-when =
    Когда?
    Примеры: <code>+5m</code>, <code>2h</code>, <code>1d</code>, <code>09:30</code>, <code>2026-05-01</code>, <code>2026-05-01 18:00</code>.
new-recurrence = Повторять?
recurrence-none = 🔹 Разово
recurrence-daily = 🔁 Ежедневно
recurrence-weekly = 🔁 Еженедельно
recurrence-monthly = 🔁 Ежемесячно
new-saved =
    ✅ Сохранено.
    Следующий запуск: <b>{ $when }</b> ({ $tz })

error-parse-time = ⚠️ Не понял время. Примеры в предыдущем сообщении.
error-empty = ⚠️ Пусто не принимается.
error-too-long = ⚠️ Слишком длинный текст.

## List
list-empty = Активных напоминаний нет.
list-header = 📋 <b>Напоминания</b> ({ $total })
list-page = Страница { $page }/{ $pages }
list-line = { $icon } <b>{ $when }</b> · { $text }
icon-once = 🔹
icon-recurring = 🔁

## Reminder view
view-text = { $icon } <b>{ $when }</b> ({ $tz })\n\n{ $text }
view-recurrence = <i>Повтор: { $recurrence }</i>
btn-cancel-reminder = ❌ Отменить
btn-delete = 🗑 Удалить
btn-snooze-10m = 💤 +10 мин
btn-snooze-1h = 💤 +1 час
btn-snooze-1d = 💤 +1 день

cancelled = ✅ Напоминание отменено.
deleted = 🗑 Удалено.
snoozed = 💤 Отложено до <b>{ $when }</b>.

## Fired message
fired = ⏰ <b>Напоминание</b>\n\n{ $text }

## Settings
settings-title = ⚙️ <b>Настройки</b>
settings-language = 🌐 Язык
settings-timezone = 🌍 Часовой пояс: { $tz }
settings-timezone-prompt =
    Выбери таймзону или введи IANA-имя вручную (например, <code>Europe/Paris</code>).
settings-timezone-saved = ✅ Таймзона установлена: <b>{ $tz }</b>.
error-invalid-tz = ⚠️ Неизвестная таймзона. Примеры: <code>Europe/Moscow</code>, <code>Asia/Tbilisi</code>.

language-ru = 🇷🇺 Русский
language-en = 🇬🇧 English
language-set = 🌐 Язык переключён.
