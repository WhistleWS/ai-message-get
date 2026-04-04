#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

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
    echo "$name: stale pid file ($pid)"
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

show_status "backend" "$RUN_DIR/api.pid" "8000"
show_status "web" "$RUN_DIR/web.pid" "3000"
