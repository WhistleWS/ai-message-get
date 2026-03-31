#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

VALID_STATUS = {
    "not_started": "[ ]",
    "in_progress": "[~]",
    "done": "[x]",
}


def find_project_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "docs" / "superpowers" / "runtime" / "pulse-auto-coder" / "references" / "task-index.json").exists():
            return candidate
        if (candidate / "prd.md").exists() and (candidate / "docs" / "superpowers").exists():
            return candidate
    raise SystemExit("Could not find project root.")


def task_index_path(root: Path) -> Path:
    return root / "docs" / "superpowers" / "runtime" / "pulse-auto-coder" / "references" / "task-index.json"


def schedule_path(root: Path) -> Path:
    return root / "docs" / "superpowers" / "runtime" / "pulse-auto-coder" / "references" / "06-schedule.md"


def runtime_references_dir(root: Path) -> Path:
    return root / "docs" / "superpowers" / "runtime" / "pulse-auto-coder" / "references"


def mirror_references_dir(root: Path) -> Path:
    return root / ".codex" / "skills" / "pulse-auto-coder" / "references"


def load_tasks(root: Path) -> list[dict]:
    index = task_index_path(root)
    if not index.exists():
        raise SystemExit("task-index.json not found. Run sync_spec.py first.")
    return json.loads(index.read_text(encoding="utf-8"))


def choose_task(tasks: list[dict], task_id: str | None) -> dict | None:
    if task_id:
        for task in tasks:
            if task["id"] == task_id:
                return task
        return None
    for wanted in ("in_progress", "not_started"):
        for task in tasks:
            if task["status"] == wanted:
                return task
    return None


def infer_task_status(task: dict) -> str:
    steps = task.get("steps", [])
    if not steps:
        return task["status"]
    if all(step["status"] == "done" for step in steps):
        return "done"
    if any(step["status"] == "in_progress" for step in steps):
        return "in_progress"
    if all(step["status"] == "not_started" for step in steps):
        return "not_started"
    return "in_progress"


def apply_task_status(task: dict, status: str) -> None:
    steps = task.get("steps", [])
    if status == "done":
        for step in steps:
            step["status"] = "done"
    elif status == "not_started":
        for step in steps:
            step["status"] = "not_started"
    elif status == "in_progress" and steps:
        for step in steps:
            if step["status"] == "in_progress":
                break
        else:
            first_open = next((step for step in steps if step["status"] != "done"), None)
            if first_open:
                first_open["status"] = "in_progress"
            elif steps:
                steps[-1]["status"] = "in_progress"
    task["status"] = infer_task_status(task)


def render_schedule(tasks: list[dict]) -> str:
    lines = [
        "# Schedule",
        "",
        "Task status markers:",
        "",
        "- `[ ]` not started",
        "- `[~]` in progress",
        "- `[x]` completed",
        "",
    ]
    phase_groups: dict[str, list[dict]] = {}
    for task in tasks:
        phase_groups.setdefault(task["phase_id"], []).append(task)

    for phase_id, phase_tasks in phase_groups.items():
        phase_title = phase_tasks[0]["phase_title"]
        lines.extend([f"## {phase_id} - {phase_title}", "", "| ID | Status | Task |", "| --- | --- | --- |"])
        for task in phase_tasks:
            lines.append(f"- {VALID_STATUS[task['status']]} {task['id']} | {task['title']} |")
        lines.append("")
        for task in phase_tasks:
            lines.append(f"### {task['id']} {task['title']}")
            if task.get("files"):
                lines.append("")
                lines.append("Files:")
                for item in task["files"]:
                    lines.append(f"- {item}")
            lines.append("")
            lines.append("Steps:")
            for step in task.get("steps", []):
                lines.append(f"- {VALID_STATUS[step['status']]} {step['id']} {step['title']}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def rewrite_schedule(root: Path, tasks: list[dict]) -> None:
    schedule = schedule_path(root)
    schedule.write_text(render_schedule(tasks), encoding="utf-8")
    task_index_path(root).write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    mirror_references(root)


def mirror_references(root: Path) -> None:
    source_dir = runtime_references_dir(root)
    target_dir = mirror_references_dir(root)
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        for path in source_dir.iterdir():
            if path.is_file():
                shutil.copy2(path, target_dir / path.name)
    except PermissionError:
        return


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--set", nargs=2, metavar=("TASK_ID", "STATUS"))
    args = parser.parse_args()

    root = find_project_root(Path.cwd())
    tasks = load_tasks(root)

    if args.set:
        target_id, status = args.set
        if status not in VALID_STATUS:
            raise SystemExit(f"Unsupported status: {status}")
        found = False
        for task in tasks:
            if task["id"] == target_id:
                apply_task_status(task, status)
                found = True
                break
            for step in task.get("steps", []):
                if step["id"] == target_id:
                    step["status"] = status
                    task["status"] = infer_task_status(task)
                    found = True
                    break
        if not found:
            raise SystemExit(f"Task or step not found: {target_id}")
        rewrite_schedule(root, tasks)
        print(f"Updated {target_id} -> {status}")
        return

    task = choose_task(tasks, args.task_id)
    if not task:
        print("No pending tasks.")
        return

    result = {
        "task_id": task["id"],
        "status": task["status"],
        "title": task["title"],
        "phase": {"id": task["phase_id"], "title": task["phase_title"]},
        "files": task.get("files", []),
        "steps": task.get("steps", []),
        "references": [
            "docs/superpowers/runtime/pulse-auto-coder/references/01-overview.md",
            "docs/superpowers/runtime/pulse-auto-coder/references/03-ui.md",
            "docs/superpowers/runtime/pulse-auto-coder/references/04-architecture.md",
            "docs/superpowers/runtime/pulse-auto-coder/references/05-testing.md",
            "docs/superpowers/runtime/pulse-auto-coder/references/06-schedule.md",
        ],
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"{task['id']} [{task['status']}] {task['title']}")
    print(f"Phase: {task['phase_id']} {task['phase_title']}")
    print("Files:")
    for item in task.get("files", []):
        print(f"- {item}")
    print("Steps:")
    for step in task.get("steps", []):
        print(f"- {step['id']} [{step['status']}] {step['title']}")
    print("References:")
    for ref in result["references"]:
        print(f"- {ref}")


if __name__ == "__main__":
    main()
