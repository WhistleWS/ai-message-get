#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], cwd: Path) -> str:
    result = subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)
    return result.stdout.strip()


def find_project_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "prd.md").exists() and (candidate / "docs" / "superpowers").exists():
            return candidate
    raise SystemExit("Could not find project root.")


def load_current_task(root: Path) -> dict:
    output = run([sys.executable, ".codex/skills/pulse-auto-coder/scripts/query_tasks.py", "--json"], root)
    return json.loads(output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id")
    parser.add_argument("--next", action="store_true", help="Prepare the next task after marking this one done.")
    parser.add_argument("--inline", action="store_true", help="When combined with --next, prepare inline execution.")
    args = parser.parse_args()

    root = find_project_root(Path.cwd())
    task = load_current_task(root)
    target_id = args.task_id or task["task_id"]

    run(
        [
            sys.executable,
            ".codex/skills/pulse-auto-coder/scripts/query_tasks.py",
            "--set",
            target_id,
            "done",
        ],
        root,
    )

    print(f"Marked {target_id} as done.")

    if args.next:
        prepare = [sys.executable, ".codex/skills/pulse-auto-coder/scripts/prepare_execution.py"]
        if args.inline:
            prepare.append("--inline")
        output = run(prepare, root)
        print(output)


if __name__ == "__main__":
    main()
