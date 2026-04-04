# AI & GitHub Pulse

A local-first AI signal board that aggregates news, papers, and GitHub trends into a Daily.dev-inspired reading surface.

## Stack

- Backend: FastAPI
- Frontend: Next.js 15
- Queue: Redis + Celery-style worker boundary
- Data: PostgreSQL + pgvector-ready schema
- Access: Docker Compose locally, Cloudflare Tunnel remotely

## Local Development

1. Copy `.env.example` to `.env` if you need local overrides.
2. Start services with `docker compose up --build`.
3. Visit `http://localhost:3000` for the web UI.
4. Visit `http://localhost:8000/docs` for API docs.

## One-Command Local Run

Run the local SQLite-backed stack without Docker:

```bash
./scripts/dev-up.sh
```

Check status:

```bash
./scripts/dev-status.sh
```

Stop both services:

```bash
./scripts/dev-down.sh
```

Logs are written to:

- `.run/api.log`
- `.run/web.log`

## Auto Refresh Cadence

- The backend refreshes the feed automatically every day at `08:00` in the configured `REFRESH_TIMEZONE`.
- If the service was offline at `08:00`, startup will catch up once after boot when it detects that day's refresh was missed.
- Default local settings are:
  - `REFRESH_SCHEDULE_HOUR=8`
  - `REFRESH_SCHEDULER_ENABLED=true`
  - `REFRESH_TIMEZONE=Asia/Shanghai`
- Manual refresh is still available from the web UI and `POST /api/feed/refresh`.

## Verification

- Backend: `cd backend && python3 -m pytest`
- Web unit tests: `cd web && pnpm test`
- Web e2e: `cd web && pnpm playwright test`

## Notes

- This project is personal-use only. There is no auth layer in the current scope.
- Frontend layout and card structure follow `ux.md`.
- Generated task references live in `docs/superpowers/runtime/pulse-auto-coder/references` and are mirrored into `.codex/skills/pulse-auto-coder/references`.
