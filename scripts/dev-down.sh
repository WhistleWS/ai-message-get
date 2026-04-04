#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT_DIR/.run"

stop_from_pid_file() {
  local name="$1"
  local pid_file="$2"

  if [[ ! -f "$pid_file" ]]; then
    echo "$name not running"
    return
  fi

  local pid
  pid="$(cat "$pid_file")"
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid"
    echo "stopped $name ($pid)"
  else
    echo "$name pid file existed but process $pid was already gone"
  fi
  rm -f "$pid_file"
}

stop_from_pid_file "backend" "$RUN_DIR/api.pid"
stop_from_pid_file "web" "$RUN_DIR/web.pid"
