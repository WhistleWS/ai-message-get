# Cloudflare Tunnel Runbook

## Goal

Expose the local web app remotely without opening the origin directly to the public internet.

## Steps

1. Start the local stack with `docker compose up --build`.
2. Install and authenticate `cloudflared`.
3. Create a tunnel that points to `http://localhost:3000`.
4. Route the tunnel hostname to the web service.
5. Keep the backend private and only expose the frontend entrypoint.

## Operational Notes

- Treat the tunnel as a personal remote access layer, not a public multi-user deployment.
- Keep database and Redis ports restricted to local development.
- If remote access breaks, first confirm the local web app still responds on port `3000`.
