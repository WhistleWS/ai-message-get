#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path

TASK_PATTERN = re.compile(r"^###\s+任务\s+(\d+)：(.+)$", re.MULTILINE)
STEP_PATTERN = re.compile(r"^- \[ \]\s+\*\*步骤\s+(\d+)：(.+?)\*\*$", re.MULTILINE)
HEADING_PATTERN = re.compile(r"^##\s+(.+)$", re.MULTILINE)
STATUS_BY_MARKER = {"[ ]": "not_started", "[~]": "in_progress", "[x]": "done"}
MARKER_BY_STATUS = {value: key for key, value in STATUS_BY_MARKER.items()}
CRITICAL_SECTIONS = ["架构", "数据流", "数据源与限制", "风险与约束", "最终建议"]


@dataclass
class Step:
    id: str
    title: str
    status: str = "not_started"


@dataclass
class Task:
    id: str
    phase_id: str
    phase_title: str
    title: str
    status: str = "not_started"
    files: list[str] | None = None
    steps: list[Step] | None = None


def find_project_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "prd.md").exists() and (candidate / "docs" / "superpowers").exists():
            return candidate
    raise SystemExit("Could not find project root containing prd.md and docs/superpowers/")


def latest_markdown(directory: Path) -> Path:
    files = sorted(directory.glob("*.md"))
    if not files:
        raise SystemExit(f"No markdown files found under {directory}")
    return files[-1]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def section_map(text: str) -> dict[str, str]:
    matches = list(HEADING_PATTERN.finditer(text))
    sections: dict[str, str] = {}
    for index, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        sections[title] = text[start:end].strip()
    return sections


def phase_for_task(task_number: int) -> tuple[str, str]:
    mapping = {
        1: ("P1", "Foundation"),
        2: ("P2", "Core Data APIs"),
        3: ("P3", "Ingestion and Summary"),
        4: ("P4", "Frontend Shell"),
        5: ("P5", "Delivery and Verification"),
    }
    return mapping.get(task_number, (f"P{task_number}", f"Phase {task_number}"))


def extract_tasks(plan_text: str) -> list[Task]:
    tasks: list[Task] = []
    task_matches = list(TASK_PATTERN.finditer(plan_text))
    for index, match in enumerate(task_matches):
        task_number = int(match.group(1))
        task_title = match.group(2).strip()
        start = match.end()
        end = task_matches[index + 1].start() if index + 1 < len(task_matches) else len(plan_text)
        block = plan_text[start:end]
        phase_id, phase_title = phase_for_task(task_number)
        task_id = f"{phase_id}-T1"

        files: list[str] = []
        in_files = False
        for line in block.splitlines():
            stripped = line.strip()
            if stripped == "**Files:**":
                in_files = True
                continue
            if in_files and not stripped:
                break
            if in_files and stripped.startswith("- "):
                files.append(stripped[2:].strip())

        steps = [
            Step(
                id=f"{task_id}-S{step_match.group(1)}",
                title=step_match.group(2).strip(),
            )
            for step_match in STEP_PATTERN.finditer(block)
        ]

        tasks.append(
            Task(
                id=task_id,
                phase_id=phase_id,
                phase_title=phase_title,
                title=task_title,
                files=files,
                steps=steps,
            )
        )
    return tasks


def load_existing_status(schedule_path: Path) -> tuple[dict[str, str], dict[str, str]]:
    if not schedule_path.exists():
        return {}, {}
    task_status: dict[str, str] = {}
    step_status: dict[str, str] = {}
    for line in read_text(schedule_path).splitlines():
        task_match = re.match(r"^- (\[[ ~x]\]) (P\d+-T\d+) \|", line)
        if task_match:
            task_status[task_match.group(2)] = STATUS_BY_MARKER[task_match.group(1)]
            continue
        step_match = re.match(r"^- (\[[ ~x]\]) (P\d+-T\d+-S\d+) (.+)$", line)
        if step_match:
            step_status[step_match.group(2)] = STATUS_BY_MARKER[step_match.group(1)]
    return task_status, step_status


def apply_existing_status(tasks: list[Task], task_status: dict[str, str], step_status: dict[str, str]) -> None:
    for task in tasks:
        if task.id in task_status:
            task.status = task_status[task.id]
        for step in task.steps or []:
            if step.id in step_status:
                step.status = step_status[step.id]
        if task.steps:
            if all(step.status == "done" for step in task.steps):
                task.status = "done"
            elif any(step.status == "in_progress" for step in task.steps):
                task.status = "in_progress"
            elif all(step.status == "not_started" for step in task.steps):
                task.status = "not_started"
            else:
                task.status = "in_progress"


def render_schedule(tasks: list[Task]) -> str:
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
    phase_groups: dict[str, list[Task]] = {}
    for task in tasks:
        phase_groups.setdefault(task.phase_id, []).append(task)

    for phase_id, phase_tasks in phase_groups.items():
        phase_title = phase_tasks[0].phase_title
        lines.extend([f"## {phase_id} - {phase_title}", "", "| ID | Status | Task |", "| --- | --- | --- |"])
        for task in phase_tasks:
            lines.append(f"- {MARKER_BY_STATUS[task.status]} {task.id} | {task.title} |")
        lines.append("")
        for task in phase_tasks:
            lines.append(f"### {task.id} {task.title}")
            if task.files:
                lines.append("")
                lines.append("Files:")
                for item in task.files:
                    lines.append(f"- {item}")
            lines.append("")
            lines.append("Steps:")
            for step in task.steps or []:
                lines.append(f"- {MARKER_BY_STATUS[step.status]} {step.id} {step.title}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_reference(path: Path, title: str, body: str) -> None:
    path.write_text(f"# {title}\n\n{body.strip()}\n", encoding="utf-8")


def build_testing_body(spec_sections: dict[str, str], plan_text: str) -> str:
    chunks: list[str] = []
    for key in ["风险与约束", "最终建议"]:
        value = spec_sections.get(key)
        if value:
            chunks.append(f"## {key}\n\n{value}")
    test_lines = []
    for line in plan_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("Run: `") or stripped.startswith("- `cd "):
            test_lines.append(line)
    if test_lines:
        chunks.append("## Plan Test Commands\n\n" + "\n".join(test_lines))
    return "\n\n".join(chunks)


def build_guard_metadata(output_dir: Path, spec_path: Path, plan_path: Path, spec_sections: dict[str, str]) -> dict:
    metadata_path = output_dir.parent / "plan-guard.json"
    current = {
        "spec_path": str(spec_path),
        "plan_path": str(plan_path),
        "spec_hash": sha256_text(read_text(spec_path)),
        "plan_hash": sha256_text(read_text(plan_path)),
        "critical_section_hashes": {
            name: sha256_text(spec_sections.get(name, "")) for name in CRITICAL_SECTIONS
        },
    }

    previous = {}
    if metadata_path.exists():
        previous = json.loads(metadata_path.read_text(encoding="utf-8"))

    if previous.get("plan_hash") != current["plan_hash"]:
        baseline = {
            "baseline_plan_hash": current["plan_hash"],
            "baseline_spec_hash": current["spec_hash"],
            "baseline_critical_section_hashes": current["critical_section_hashes"],
        }
    else:
        baseline = {
            "baseline_plan_hash": previous.get("baseline_plan_hash", current["plan_hash"]),
            "baseline_spec_hash": previous.get("baseline_spec_hash", current["spec_hash"]),
            "baseline_critical_section_hashes": previous.get("baseline_critical_section_hashes", current["critical_section_hashes"]),
        }

    payload = {**current, **baseline}
    metadata_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def mirror_runtime_references(root: Path, runtime_output_dir: Path) -> Path | None:
    mirror_dir = root / ".codex" / "skills" / "pulse-auto-coder" / "references"
    try:
        mirror_dir.mkdir(parents=True, exist_ok=True)
        for path in runtime_output_dir.iterdir():
            target = mirror_dir / path.name
            if path.is_file():
                shutil.copy2(path, target)
    except PermissionError:
        return None

    return mirror_dir


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Accepted for compatibility.")
    parser.parse_args()

    root = find_project_root(Path.cwd())
    prd_path = root / "prd.md"
    ux_path = root / "ux.md"
    spec_path = latest_markdown(root / "docs" / "superpowers" / "specs")
    plan_path = latest_markdown(root / "docs" / "superpowers" / "plans")

    output_dir = root / "docs" / "superpowers" / "runtime" / "pulse-auto-coder" / "references"
    output_dir.mkdir(parents=True, exist_ok=True)
    schedule_md = output_dir / "06-schedule.md"

    prd_text = read_text(prd_path)
    ux_text = read_text(ux_path)
    spec_text = read_text(spec_path)
    plan_text = read_text(plan_path)
    spec_sections = section_map(spec_text)
    tasks = extract_tasks(plan_text)
    task_status, step_status = load_existing_status(schedule_md)
    apply_existing_status(tasks, task_status, step_status)

    write_reference(output_dir / "01-overview.md", "Overview", "\n\n".join([
        f"Project root: `{root}`",
        f"Source spec: `{spec_path.name}`",
        f"Source plan: `{plan_path.name}`",
        "",
        section_map(prd_text).get("1. 产品概述", prd_text),
    ]))
    write_reference(output_dir / "02-product.md", "Product Requirements", prd_text)
    write_reference(output_dir / "03-ui.md", "UI Reference", ux_text)
    write_reference(output_dir / "04-architecture.md", "Architecture", spec_text)
    write_reference(output_dir / "05-testing.md", "Testing and Acceptance", build_testing_body(spec_sections, plan_text))
    schedule_md.write_text(render_schedule(tasks), encoding="utf-8")
    (output_dir / "task-index.json").write_text(
        json.dumps([asdict(task) for task in tasks], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    build_guard_metadata(output_dir, spec_path, plan_path, spec_sections)
    mirror_dir = mirror_runtime_references(root, output_dir)
    print(f"Synced references into {output_dir}")
    if mirror_dir is not None:
        print(f"Mirrored references into {mirror_dir}")
    else:
        print("Skipped mirroring into .codex references because the workspace permissions do not allow writing there.")


if __name__ == "__main__":
    main()
