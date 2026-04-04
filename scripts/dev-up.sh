#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"
BACKEND_DIR="$ROOT_DIR/backend"
WEB_DIR="$ROOT_DIR/web"
BACKEND_VENV="$BACKEND_DIR/.venv"
BACKEND_LOG="$RUN_DIR/api.log"
WEB_LOG="$RUN_DIR/web.log"
BACKEND_PID_FILE="$RUN_DIR/api.pid"
WEB_PID_FILE="$RUN_DIR/web.pid"

mkdir -p "$RUN_DIR"

is_running() {
  local pid_file="$1"
  [[ -f "$pid_file" ]] || return 1
  local pid
  pid="$(cat "$pid_file")"
  kill -0 "$pid" 2>/dev/null
}

start_backend() {
  if is_running "$BACKEND_PID_FILE"; then
    echo "backend already running on pid $(cat "$BACKEND_PID_FILE")"
    return
  fi

  if [[ ! -d "$BACKEND_VENV" ]]; then
    python3 -m venv "$BACKEND_VENV"
  fi

  (
    cd "$BACKEND_DIR"
    source "$BACKEND_VENV/bin/activate"
    pip install -e .[dev] >/dev/null
  )

  nohup bash -lc "
    cd '$BACKEND_DIR'
    source '$BACKEND_VENV/bin/activate'
    APP_ENV=local \
    DATABASE_URL=sqlite:///./pulse.db \
    API_BASE_URL=http://127.0.0.1:8000 \
    python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
  " >"$BACKEND_LOG" 2>&1 &
  echo $! >"$BACKEND_PID_FILE"
  echo "backend started on http://127.0.0.1:8000"
}

start_web() {
  if is_running "$WEB_PID_FILE"; then
    echo "web already running on pid $(cat "$WEB_PID_FILE")"
    return
  fi

  (
    cd "$WEB_DIR"
    pnpm install >/dev/null
  )

  nohup bash -lc "
    cd '$WEB_DIR'
    API_BASE_URL=http://127.0.0.1:8000 \
    NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000 \
    pnpm dev --hostname 127.0.0.1 --port 3000
  " >"$WEB_LOG" 2>&1 &
  echo $! >"$WEB_PID_FILE"
  echo "web started on http://127.0.0.1:3000"
}

start_backend
start_web

echo "logs:"
echo "  backend -> $BACKEND_LOG"
echo "  web     -> $WEB_LOG"
echo "stop with: $ROOT_DIR/scripts/dev-down.sh"
