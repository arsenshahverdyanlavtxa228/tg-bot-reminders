# tg-bot-reminders

[![CI](https://github.com/arsenshahverdyanlavtxa228/tg-bot-reminders/actions/workflows/ci.yml/badge.svg)](https://github.com/arsenshahverdyanlavtxa228/tg-bot-reminders/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-2ea44f)](https://github.com/aiogram/aiogram)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Docker](https://img.shields.io/badge/docker-ready-2496ed.svg?logo=docker&logoColor=white)](Dockerfile)

> Telegram reminders bot.
> Recurring schedules (daily / weekly / monthly), snooze (+10m / +1h / +1d), per-user IANA timezones. APScheduler + SQLAlchemy, fully async.

---

## ✨ Features

- ⏰ **Flexible scheduling** — type `+5m`, `2h`, `1d`, `09:30`, `2026-05-01`, or `2026-05-01 18:00`.
- 🔁 **Recurring reminders** — daily / weekly / monthly. Monthly is calendar-aware (Jan 31 → Feb 28 in non-leap years).
- 💤 **Snooze** — three buttons on every fired message: +10 min, +1 hour, +1 day.
- 🌍 **Per-user timezone** — pick from a popular-list or type any IANA name (`Europe/Moscow`, `Asia/Tokyo`, …).
- 🌐 **Per-user language** — RU / EN, add more by dropping a folder in `locales/`.
- 💾 **Persistent by design** — reminders live in the DB; scheduler rehydrates on startup, so a restart never drops anything.
- 🐳 **Production Dockerfile** — multi-stage, non-root, `tzdata` included for timezone math.
- 🚀 **One-click deploy** recipes for Railway, Render, Fly.io.
- ✅ **Type-safe** — ruff + mypy `strict` + pytest matrix on Python 3.11 / 3.12 / 3.13.

## 📸 Preview

```
⏰ Reminder

Walk the dog 🐕

[ 💤 +10 min ] [ 💤 +1 hour ] [ 💤 +1 day ]
```

---

## 🚀 Quick start

### 1. Create a bot

Open [@BotFather](https://t.me/BotFather) → `/newbot` → save the token.

### 2. Pick a deploy target

| Target | Difficulty | Cost | Storage |
|---|---|---|---|
| [Docker (local / VPS)](#-docker-local-or-vps) | ⭐ | free | volume |
| [Railway](#-railway) | ⭐ | free trial → $5/mo | volume |
| [Render](#-render) | ⭐⭐ | free worker | 1 GB disk |
| [Fly.io](#-flyio) | ⭐⭐ | free small VM | volume |

### 🐳 Docker (local or VPS)

```bash
git clone https://github.com/arsenshahverdyanlavtxa228/tg-bot-reminders.git
cd tg-bot-reminders
cp .env.example .env       # fill BOT_TOKEN (and DEFAULT_TIMEZONE if you like)
docker compose up -d --build
docker compose logs -f bot
```

### 🚂 Railway

[![Deploy on Railway](https://railway.com/button.svg)](https://railway.com/template)

1. Fork this repo.
2. Railway → **New Project → Deploy from GitHub** → pick the fork.
3. **Variables** → add `BOT_TOKEN`.
4. **Settings → Volumes** → mount at `/app/data`.
5. Deploy.

### 🎨 Render

1. Fork this repo.
2. [render.com](https://render.com) → **New → Blueprint** → pick the fork.
3. Render reads `render.yaml` and prompts for `BOT_TOKEN`.
4. **Apply**. Worker deploys with a 1 GB disk.

### 🎈 Fly.io

```bash
fly launch --copy-config --no-deploy
fly volumes create bot_data --size 1
fly secrets set BOT_TOKEN=xxxxxx
fly deploy
```

---

## ⚙️ Configuration

All settings are environment variables. See [`.env.example`](.env.example).

| Variable | Required | Default | Description |
|---|---|---|---|
| `BOT_TOKEN` | ✅ | — | Token from [@BotFather](https://t.me/BotFather). |
| `DATABASE_URL` | — | `sqlite+aiosqlite:///./data/bot.db` | Any SQLAlchemy async URL (Postgres via `postgresql+asyncpg://…`). |
| `DEFAULT_LOCALE` | — | `ru` | `ru` / `en`. Per-user override from settings. |
| `DEFAULT_TIMEZONE` | — | `UTC` | IANA name (`Europe/Moscow`, `America/New_York`). Per-user override. |
| `LOG_LEVEL` | — | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR`. |
| `DROP_PENDING_UPDATES` | — | `false` | Drop stale updates on startup. |
| `SCHEDULER_TICK_SECONDS` | — | `5` | Reserved for future use (current scheduler uses exact-time triggers). |

## 🎮 How to use

```
/start
 ├─ ➕ New reminder       text → when → recurrence
 │   ↳ when: +5m, 2h, 1d, 09:30, 2026-05-01, 2026-05-01 18:00
 │   ↳ recurrence: once / daily / weekly / monthly
 │
 ├─ 📋 My reminders       paginated list; tap to view, cancel, delete
 │   ↳ on view: ❌ cancel, 🗑 delete
 │
 └─ ⚙️ Settings
     ├─ 🌐 Language (RU / EN)
     └─ 🌍 Timezone (popular picker or any IANA name)

When a reminder fires you get:
    ⏰ Reminder
    {your text}
    [💤 +10 min] [💤 +1 hour] [💤 +1 day]
```

Recurring reminders auto-reschedule after firing. Monthly is calendar-aware — Jan 31 rolls to Feb 28 (or Feb 29 in a leap year).

---

## 🧑‍💻 Local development

```bash
make dev         # create .venv + install runtime & dev deps
cp .env.example .env
make run
```

```bash
make lint         # ruff check
make fmt          # ruff format + auto-fix
make typecheck    # mypy strict
make test         # pytest
make cov          # tests with HTML coverage
```

### Project layout

```
src/bot/
  __main__.py              entrypoint — bot + dispatcher + scheduler
  config.py                pydantic-settings (.env loader, TZ validation)
  handlers/
    menu.py                /start + main menu
    new_reminder.py        FSM: text → when → recurrence
    list_reminders.py      paginated active-reminders list
    view.py                per-reminder view, cancel, delete
    snooze.py              +10m / +1h / +1d buttons on fired messages
    settings.py            language, timezone
    common.py              cancel-button detection, small formatters
  keyboards/common.py      inline + reply keyboard builders
  middlewares/
    db.py                  session + ensure_user + Repository
    i18n.py                per-user translator
  database/
    models.py              User, Reminder, Recurrence
    repo.py                user-scoped data access
    session.py             async engine + session factory
  services/
    scheduler.py           AsyncIOScheduler wrapper + fire_reminder job
    runtime.py             module-level bot/factory/i18n refs for scheduled jobs
    time_parser.py         relative / HH:MM / date / datetime parsing
    timezones.py           IANA validation, local ↔ UTC, next_occurrence()
    i18n.py                Fluent-based translator
  locales/ru/main.ftl
  locales/en/main.ftl
  states/reminders.py      FSM state groups
```

---

## 🏗 Architecture notes

- **Time storage**: all `fire_at` values are **naive UTC** datetimes. Display converts to the user's timezone on the fly.
- **Scheduler**: `AsyncIOScheduler` with an in-memory job store. The source of truth is the `reminders` table — on startup the scheduler rehydrates every active row. This means a restart never drops a reminder, even across hours of downtime.
- **Fire job** (`fire_reminder(reminder_id)`) reaches the bot and session factory through module-level refs (set in `runtime.py`). APScheduler can't serialize those on its own, so we sidestep it.
- **Recurring**: after a job fires, `next_occurrence()` computes the next UTC time from the recurrence kind and reschedules. Monthly clamps to the last valid day of the target month.

## 🌍 Adding a new language

1. Copy `src/bot/locales/en/main.ftl` into `src/bot/locales/<lang>/main.ftl`.
2. Translate values. Keep keys identical.
3. Extend the language keyboard in `keyboards/common.py`.
4. Restart the bot.

## 🗺️ Roadmap ideas

- Natural-language time parsing (`"tomorrow at 9"`, `"in half an hour"`).
- Cron-expression recurrence for power users.
- Group / channel reminders (currently DM only).
- Edit reminder text / time / recurrence in place.
- Reminder templates (copy an existing one).

## 🤝 Contributing

PRs and issues welcome. Before submitting:

1. `make lint fmt typecheck test` all green.
2. Update `CHANGELOG.md` under `[Unreleased]`.

## 📄 License

[MIT](LICENSE) — do whatever, just keep the notice.
