#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="${DEV_UP_RUN_DIR:-$ROOT_DIR/.run}"
BACKEND_PORT="${DEV_UP_BACKEND_PORT:-8000}"
WEB_PORT="${DEV_UP_WEB_PORT:-3000}"

pid_for_port() {
  local port="$1"
  lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null | head -n 1 || true
}

wait_for_exit() {
  local pid="$1"
  local attempts="${2:-20}"

  for ((i = 1; i <= attempts; i += 1)); do
    if ! kill -0 "$pid" 2>/dev/null; then
      return 0
    fi
    sleep 0.2
  done

  return 1
}

stop_from_pid_file() {
  local name="$1"
  local pid_file="$2"
  local port="$3"

  if [[ ! -f "$pid_file" ]]; then
    local port_pid
    port_pid="$(pid_for_port "$port")"
    if [[ -n "$port_pid" ]]; then
      kill "$port_pid"
      echo "stopped $name from port $port ($port_pid)"
      return
    fi
    echo "$name not running"
    return
  fi

  local pid
  pid="$(cat "$pid_file")"
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
    wait_for_exit "$pid" || true
    echo "stopped $name ($pid)"
  else
    local port_pid
    port_pid="$(pid_for_port "$port")"
    if [[ -n "$port_pid" ]]; then
      kill "$port_pid"
      wait_for_exit "$port_pid" || true
      echo "stopped $name from port $port ($port_pid)"
    else
      echo "$name pid file existed but process $pid was already gone"
    fi
  fi
  rm -f "$pid_file"
}

stop_from_pid_file "backend" "$RUN_DIR/api.pid" "$BACKEND_PORT"
stop_from_pid_file "web" "$RUN_DIR/web.pid" "$WEB_PORT"
