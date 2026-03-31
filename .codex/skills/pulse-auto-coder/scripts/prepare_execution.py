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


def runtime_dir(root: Path) -> Path:
    return root / "docs" / "superpowers" / "runtime" / "pulse-auto-coder"


def references_dir(root: Path) -> Path:
    return runtime_dir(root) / "references"


def load_task(root: Path, task_id: str | None) -> dict:
    query = [sys.executable, ".codex/skills/pulse-auto-coder/scripts/query_tasks.py", "--json"]
    if task_id:
        query.extend(["--task-id", task_id])
    output = run(query, root)
    return json.loads(output)


def load_plan_path(root: Path) -> Path:
    plans = sorted((root / "docs" / "superpowers" / "plans").glob("*.md"))
    if not plans:
        raise SystemExit("No plan files found.")
    return plans[-1]


def write_brief(root: Path, task: dict, mode: str) -> Path:
    plan_path = load_plan_path(root)
    brief_path = runtime_dir(root) / "07-execution-brief.md"
    runtime_dir(root).mkdir(parents=True, exist_ok=True)

    skill_name = "superpowers:subagent-driven-development" if mode == "subagent" else "superpowers:executing-plans"
    mode_label = "Subagent-Driven" if mode == "subagent" else "Inline Execution"
    refs = "\n".join(f"- `{ref}`" for ref in task["references"])
    files = "\n".join(f"- {item}" for item in task["files"])
    steps = "\n".join(f"- {step['id']} [{step['status']}] {step['title']}" for step in task["steps"])

    text = f"""# Execution Brief

## Task

- Task ID: `{task['task_id']}`
- Status: `{task['status']}`
- Title: {task['title']}
- Phase: `{task['phase']['id']}` {task['phase']['title']}

## Recommended Superpowers Skill

- Mode: `{mode_label}`
- Use: `{skill_name}`

## Plan Source

- `{plan_path}`

## Files In Scope

{files}

## Steps

{steps}

## References To Read

{refs}

## Execution Rules

- Read the task-specific references first.
- Treat the plan and spec as the source of truth.
- Keep the task scope tight.
- Run the relevant tests before marking the task done.
- After finishing, update the task status with:

```bash
python .codex/skills/pulse-auto-coder/scripts/query_tasks.py --set {task['task_id']} done
```
"""
    brief_path.write_text(text, encoding="utf-8")
    return brief_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id")
    parser.add_argument("--inline", action="store_true")
    parser.add_argument("--no-mark", action="store_true")
    args = parser.parse_args()

    root = find_project_root(Path.cwd())
    run([sys.executable, ".codex/skills/pulse-auto-coder/scripts/sync_spec.py"], root)
    task = load_task(root, args.task_id)

    if not args.no_mark and task["status"] == "not_started":
        run(
            [
                sys.executable,
                ".codex/skills/pulse-auto-coder/scripts/query_tasks.py",
                "--set",
                task["task_id"],
                "in_progress",
            ],
            root,
        )
        task = load_task(root, task["task_id"])

    mode = "inline" if args.inline else "subagent"
    brief_path = write_brief(root, task, mode)
    print(f"Prepared {task['task_id']} for {mode}.")
    print(f"Execution brief: {brief_path}")
    print(f"Recommended skill: {'superpowers:executing-plans' if args.inline else 'superpowers:subagent-driven-development'}")


if __name__ == "__main__":
    main()
