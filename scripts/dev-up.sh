#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="${DEV_UP_RUN_DIR:-$ROOT_DIR/.run}"
BACKEND_DIR="${DEV_UP_BACKEND_DIR:-$ROOT_DIR/backend}"
WEB_DIR="${DEV_UP_WEB_DIR:-$ROOT_DIR/web}"
BACKEND_VENV="${DEV_UP_BACKEND_VENV:-$BACKEND_DIR/.venv}"
BACKEND_PORT="${DEV_UP_BACKEND_PORT:-8000}"
WEB_PORT="${DEV_UP_WEB_PORT:-3000}"
BACKEND_LOG="${DEV_UP_BACKEND_LOG:-$RUN_DIR/api.log}"
WEB_LOG="${DEV_UP_WEB_LOG:-$RUN_DIR/web.log}"
BACKEND_PID_FILE="${DEV_UP_BACKEND_PID_FILE:-$RUN_DIR/api.pid}"
WEB_PID_FILE="${DEV_UP_WEB_PID_FILE:-$RUN_DIR/web.pid}"
BACKEND_HEALTH_URL="${DEV_UP_BACKEND_HEALTH_URL:-http://127.0.0.1:${BACKEND_PORT}/health}"
WEB_HEALTH_URL="${DEV_UP_WEB_HEALTH_URL:-http://127.0.0.1:${WEB_PORT}}"
BACKEND_CMD="${DEV_UP_BACKEND_CMD:-APP_ENV=local DATABASE_URL=sqlite:///./pulse.db API_BASE_URL=http://127.0.0.1:${BACKEND_PORT} \"$BACKEND_VENV/bin/python3\" -m uvicorn app.main:app --host 127.0.0.1 --port ${BACKEND_PORT}}"
WEB_CMD="${DEV_UP_WEB_CMD:-API_BASE_URL=http://127.0.0.1:${BACKEND_PORT} NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:${BACKEND_PORT} ./node_modules/.bin/next dev --hostname 127.0.0.1 --port ${WEB_PORT}}"
SKIP_INSTALL="${DEV_UP_SKIP_INSTALL:-0}"

mkdir -p "$RUN_DIR"

cleanup_stale_pid() {
  local pid_file="$1"
  [[ -f "$pid_file" ]] || return 0
  local pid
  pid="$(cat "$pid_file")"
  if ! kill -0 "$pid" 2>/dev/null; then
    rm -f "$pid_file"
  fi
}

is_running() {
  local pid_file="$1"
  [[ -f "$pid_file" ]] || return 1
  local pid
  pid="$(cat "$pid_file")"
  kill -0 "$pid" 2>/dev/null
}

wait_for_http() {
  local name="$1"
  local url="$2"
  local attempts="${3:-40}"
  local delay="${4:-0.5}"

  for ((i = 1; i <= attempts; i += 1)); do
    if curl -fsS "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$delay"
  done

  echo "$name failed to become ready: $url" >&2
  return 1
}

start_detached() {
  local workdir="$1"
  local command="$2"
  local log_file="$3"
  local pid_file="$4"

  python3 "$ROOT_DIR/scripts/run_detached.py" \
    --cwd "$workdir" \
    --log "$log_file" \
    --pid-file "$pid_file" \
    --command "$command"
}

start_backend() {
  cleanup_stale_pid "$BACKEND_PID_FILE"
  if is_running "$BACKEND_PID_FILE"; then
    echo "backend already running on pid $(cat "$BACKEND_PID_FILE")"
    return
  fi

  if [[ "$SKIP_INSTALL" != "1" ]]; then
    if [[ ! -d "$BACKEND_VENV" ]]; then
      python3 -m venv "$BACKEND_VENV"
    fi

    (
      cd "$BACKEND_DIR"
      source "$BACKEND_VENV/bin/activate"
      pip install -e .[dev] >/dev/null
    )
  fi

  start_detached "$BACKEND_DIR" "$BACKEND_CMD" "$BACKEND_LOG" "$BACKEND_PID_FILE"
  wait_for_http "backend" "$BACKEND_HEALTH_URL"
  if ! is_running "$BACKEND_PID_FILE"; then
    echo "backend exited unexpectedly; see $BACKEND_LOG" >&2
    return 1
  fi
  echo "backend started on http://127.0.0.1:${BACKEND_PORT}"
}

start_web() {
  cleanup_stale_pid "$WEB_PID_FILE"
  if is_running "$WEB_PID_FILE"; then
    echo "web already running on pid $(cat "$WEB_PID_FILE")"
    return
  fi

  if [[ "$SKIP_INSTALL" != "1" ]]; then
    (
      cd "$WEB_DIR"
      pnpm install >/dev/null
    )
  fi

  start_detached "$WEB_DIR" "$WEB_CMD" "$WEB_LOG" "$WEB_PID_FILE"
  wait_for_http "web" "$WEB_HEALTH_URL"
  if ! is_running "$WEB_PID_FILE"; then
    echo "web exited unexpectedly; see $WEB_LOG" >&2
    return 1
  fi
  echo "web started on http://127.0.0.1:${WEB_PORT}"
}

start_backend
start_web

echo "logs:"
echo "  backend -> $BACKEND_LOG"
echo "  web     -> $WEB_LOG"
echo "stop with: $ROOT_DIR/scripts/dev-down.sh"
