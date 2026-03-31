#!/usr/bin/env python3
from __future__ import annotations

import argparse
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--done", metavar="TASK_ID", help="Mark a finished task done before preparing the next one.")
    parser.add_argument("--inline", action="store_true", help="Prepare inline execution instead of subagent-driven execution.")
    parser.add_argument("--no-mark", action="store_true", help="Do not mark the selected task as in progress during prepare.")
    parser.add_argument("--task-id", help="Prepare a specific task instead of the default next task.")
    parser.add_argument("--force-plan", action="store_true", help="Continue even if the spec changed in plan-critical sections.")
    args = parser.parse_args()

    root = find_project_root(Path.cwd())

    if args.done:
        print(
            run(
                [
                    sys.executable,
                    ".codex/skills/pulse-auto-coder/scripts/complete_task.py",
                    "--task-id",
                    args.done,
                ],
                root,
            )
        )

    run([sys.executable, ".codex/skills/pulse-auto-coder/scripts/sync_spec.py"], root)
    guard_output = run([sys.executable, ".codex/skills/pulse-auto-coder/scripts/plan_guard.py", "--json"], root)
    if '"status": "needs_plan_review"' in guard_output and not args.force_plan:
        print("Spec drift affects plan-critical sections. Refresh the implementation plan before continuing.")
        print(guard_output)
        print("Recommended next step: use superpowers:writing-plans on the updated spec, then rerun run_cycle.py")
        return

    prepare = [sys.executable, ".codex/skills/pulse-auto-coder/scripts/prepare_execution.py"]
    if args.inline:
        prepare.append("--inline")
    if args.no_mark:
        prepare.append("--no-mark")
    if args.task_id:
        prepare.extend(["--task-id", args.task_id])

    print(run(prepare, root))


if __name__ == "__main__":
    main()
