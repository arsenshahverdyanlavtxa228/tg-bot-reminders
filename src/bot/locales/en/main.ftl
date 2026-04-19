## Menu
start-welcome =
    ⏰ <b>Reminders</b>

    Create reminders and I'll ping you at the right moment.
    Recurring, snooze, your own timezone.
menu-new = ➕ New reminder
menu-list = 📋 My reminders
menu-settings = ⚙️ Settings

back = ⬅️ Back
cancel = ✖️ Cancel
skip = ⏭ Skip

## New reminder
new-text = What should I remind you about? Type it.
new-when =
    When?
    Examples: <code>+5m</code>, <code>2h</code>, <code>1d</code>, <code>09:30</code>, <code>2026-05-01</code>, <code>2026-05-01 18:00</code>.
new-recurrence = Repeat?
recurrence-none = 🔹 Once
recurrence-daily = 🔁 Daily
recurrence-weekly = 🔁 Weekly
recurrence-monthly = 🔁 Monthly
new-saved =
    ✅ Saved.
    Next fire: <b>{ $when }</b> ({ $tz })

error-parse-time = ⚠️ Couldn't parse the time. See examples above.
error-empty = ⚠️ Can't be empty.
error-too-long = ⚠️ Text is too long.

## List
list-empty = No active reminders.
list-header = 📋 <b>Reminders</b> ({ $total })
list-page = Page { $page }/{ $pages }
list-line = { $icon } <b>{ $when }</b> · { $text }
icon-once = 🔹
icon-recurring = 🔁

## Reminder view
view-text = { $icon } <b>{ $when }</b> ({ $tz })\n\n{ $text }
view-recurrence = <i>Repeat: { $recurrence }</i>
btn-cancel-reminder = ❌ Cancel
btn-delete = 🗑 Delete
btn-snooze-10m = 💤 +10 min
btn-snooze-1h = 💤 +1 hour
btn-snooze-1d = 💤 +1 day

cancelled = ✅ Reminder cancelled.
deleted = 🗑 Deleted.
snoozed = 💤 Snoozed until <b>{ $when }</b>.

## Fired message
fired = ⏰ <b>Reminder</b>\n\n{ $text }

## Settings
settings-title = ⚙️ <b>Settings</b>
settings-language = 🌐 Language
settings-timezone = 🌍 Timezone: { $tz }
settings-timezone-prompt =
    Pick a timezone or type an IANA name (e.g. <code>Europe/Paris</code>).
settings-timezone-saved = ✅ Timezone set to <b>{ $tz }</b>.
error-invalid-tz = ⚠️ Unknown timezone. Examples: <code>Europe/Moscow</code>, <code>Asia/Tbilisi</code>.

language-ru = 🇷🇺 Русский
language-en = 🇬🇧 English
language-set = 🌐 Language switched.
