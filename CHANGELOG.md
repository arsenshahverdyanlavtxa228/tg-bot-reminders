# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] — 2026-04-19

### Added
- Initial release.
- `/start` menu: ➕ New reminder, 📋 My reminders, ⚙️ Settings.
- New-reminder FSM: text → when → recurrence.
- Time parser: relative (`+5m`, `2h`, `1d`), `HH:MM` (rolls to tomorrow if past), `YYYY-MM-DD`, `YYYY-MM-DD HH:MM`.
- Recurrence: once / daily / weekly / monthly (calendar-aware; Jan 31 → Feb 28).
- APScheduler (AsyncIO) schedules every active reminder; the scheduler rehydrates from the database on startup.
- When a reminder fires: send the message, compute the next occurrence for recurring reminders, reschedule; one-shot reminders are marked done.
- Snooze buttons on the fired message: +10 min, +1 hour, +1 day.
- List view with pagination, per-reminder view with cancel / delete.
- Per-user timezone (IANA, with a popular-list picker) and language (RU / EN).
- SQLite default; Postgres via `DATABASE_URL` (commented compose service).
- Multi-stage Dockerfile (non-root, `tzdata` installed), docker-compose.
- Deploy recipes: Railway (`railway.json`), Render (`render.yaml`), Fly.io (`fly.toml`).
- CI: ruff lint + format check, mypy strict, pytest matrix on Python 3.11 / 3.12 / 3.13, Docker build.
- Release workflow pushes an image to GHCR on `v*.*.*` tags.

[Unreleased]: https://github.com/arsenshahverdyanlavtxa228/tg-bot-reminders/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/arsenshahverdyanlavtxa228/tg-bot-reminders/releases/tag/v0.1.0
