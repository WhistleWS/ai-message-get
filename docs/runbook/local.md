# Local Runbook

## Start the stack

1. Ensure Docker Desktop is running.
2. Run `docker compose up --build`.
3. Wait for the `api` and `web` services to bind to ports `8000` and `3000`.

## Verify

1. Open `http://localhost:8000/health` and confirm `{"status":"ok","service":"ai-github-pulse"}`.
2. Open `http://localhost:3000` and confirm the feed shell renders.
3. Run `cd backend && python3 -m pytest`.
4. Run `cd web && pnpm test`.

## Shutdown

Run `docker compose down`.
