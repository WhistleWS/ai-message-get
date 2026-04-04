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

show_status() {
  local name="$1"
  local pid_file="$2"
  local port="$3"

  if [[ -f "$pid_file" ]]; then
    local pid
    pid="$(cat "$pid_file")"
    if kill -0 "$pid" 2>/dev/null; then
      echo "$name: running (pid $pid, port $port)"
      return
    fi
    local port_pid
    port_pid="$(pid_for_port "$port")"
    if [[ -n "$port_pid" ]]; then
      echo "$name: running on port $port (pid file stale: $pid, active pid: $port_pid)"
      return
    fi
    rm -f "$pid_file"
    echo "$name: stopped"
    return
  fi

  local port_pid
  port_pid="$(pid_for_port "$port")"
  if [[ -n "$port_pid" ]]; then
    echo "$name: running on port $port (pid $port_pid, no pid file)"
    return
  fi

  echo "$name: stopped"
}

show_status "backend" "$RUN_DIR/api.pid" "$BACKEND_PORT"
show_status "web" "$RUN_DIR/web.pid" "$WEB_PORT"
