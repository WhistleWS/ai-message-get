#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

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
    echo "$name: stale pid file ($pid)"
    return
  fi

  echo "$name: stopped"
}

show_status "backend" "$RUN_DIR/api.pid" "8000"
show_status "web" "$RUN_DIR/web.pid" "3000"
