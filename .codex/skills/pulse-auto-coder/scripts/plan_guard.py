#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def find_project_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "prd.md").exists() and (candidate / "docs" / "superpowers").exists():
            return candidate
    raise SystemExit("Could not find project root.")


def metadata_path(root: Path) -> Path:
    return root / "docs" / "superpowers" / "runtime" / "pulse-auto-coder" / "plan-guard.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    root = find_project_root(Path.cwd())
    path = metadata_path(root)
    if not path.exists():
        result = {
            "status": "unknown",
            "reason": "No plan guard metadata yet. Run sync_spec.py first.",
            "changed_sections": [],
        }
    else:
        data = json.loads(path.read_text(encoding="utf-8"))
        changed_sections = [
            name
            for name, current_hash in data.get("critical_section_hashes", {}).items()
            if current_hash != data.get("baseline_critical_section_hashes", {}).get(name)
        ]
        if data.get("plan_hash") != data.get("baseline_plan_hash"):
            result = {
                "status": "ok",
                "reason": "Plan changed after the baseline snapshot. Continue with the current plan.",
                "changed_sections": [],
            }
        elif changed_sections:
            result = {
                "status": "needs_plan_review",
                "reason": "Spec changed in plan-critical sections while the plan stayed the same.",
                "changed_sections": changed_sections,
            }
        else:
            result = {
                "status": "ok",
                "reason": "No plan-critical spec drift detected.",
                "changed_sections": [],
            }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"Status: {result['status']}")
    print(f"Reason: {result['reason']}")
    if result["changed_sections"]:
        print("Changed sections:")
        for name in result["changed_sections"]:
            print(f"- {name}")


if __name__ == "__main__":
    main()
