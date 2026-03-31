---
name: pulse-auto-coder
description: Use when the user wants spec-driven implementation for the AI & GitHub Pulse project, including syncing PRD, UX, spec, and plan into phased references, querying the next unfinished or in-progress task, and resuming coding after a restart.
---

# Pulse Auto Coder

This skill turns the current project documents into a resumable implementation workflow.
It does not replace Superpowers. It acts as the project-specific control layer on top of Superpowers execution skills.

Use it when the user wants to:

- continue implementation from the existing spec and plan
- auto code the next task
- resume unfinished work after reopening the session
- query what should be built next
- sync the latest `prd.md`, `ux.md`, spec, and implementation plan into task references

## Workflow

Run these steps in order:

1. Sync the project docs into generated references.
2. Query the next task.
3. Read only the references needed for that task.
4. Prepare an execution brief for Superpowers.
5. Implement the task with a Superpowers execution skill.
6. Run the relevant tests.
6. Update task status.

## Commands

Sync the references:

```bash
python .codex/skills/pulse-auto-coder/scripts/sync_spec.py
```

Check whether the current spec drift requires a plan refresh:

```bash
python .codex/skills/pulse-auto-coder/scripts/plan_guard.py
```

Query the next task:

```bash
python .codex/skills/pulse-auto-coder/scripts/query_tasks.py
```

Query a specific task:

```bash
python .codex/skills/pulse-auto-coder/scripts/query_tasks.py --task-id P2-T1
```

Mark a task as in progress:

```bash
python .codex/skills/pulse-auto-coder/scripts/query_tasks.py --set P2-T1 in_progress
```

Mark a task as done:

```bash
python .codex/skills/pulse-auto-coder/scripts/query_tasks.py --set P2-T1 done
```

Prepare the next execution brief and mark the task as in progress:

```bash
python .codex/skills/pulse-auto-coder/scripts/prepare_execution.py
```

Prepare a specific task:

```bash
python .codex/skills/pulse-auto-coder/scripts/prepare_execution.py --task-id P3-T1
```

Prepare the task for inline execution instead of subagent-driven execution:

```bash
python .codex/skills/pulse-auto-coder/scripts/prepare_execution.py --inline
```

Complete the current task and immediately prepare the next one:

```bash
python .codex/skills/pulse-auto-coder/scripts/complete_task.py --next
```

Run the whole control cycle from one entrypoint:

```bash
python .codex/skills/pulse-auto-coder/scripts/run_cycle.py
```

Force the cycle to continue even when spec drift touches plan-critical sections:

```bash
python .codex/skills/pulse-auto-coder/scripts/run_cycle.py --force-plan
```

Mark one task done and prepare the next task in one command:

```bash
python .codex/skills/pulse-auto-coder/scripts/run_cycle.py --done P1-T1
```

## Generated References

The sync script writes project-specific files under:

`./docs/superpowers/runtime/pulse-auto-coder/references/`

Read these files progressively:

- `01-overview.md` for product goals and scope
- `02-product.md` for PRD-level requirements
- `03-ui.md` for UX and Daily.dev-inspired UI rules
- `04-architecture.md` for backend, frontend, data flow, deployment, and constraints
- `05-testing.md` for testing and acceptance rules
- `06-schedule.md` for phases, task statuses, and next steps

## Task Status Rules

Schedule markers:

- `[ ]` not started
- `[~]` in progress
- `[x]` completed

Selection order:

1. First task marked `[~]`
2. Otherwise first task marked `[ ]`
3. If the user asks for a specific task ID, use that task directly

## Implementation Rules

- Treat the spec and plan as the source of truth.
- Keep the current project personal-use only. Do not add login unless the user changes scope.
- Preserve the Daily.dev-inspired UI direction from `ux.md`.
- Respect the data-source restriction. Do not design bypasses for restricted platforms.
- Add concise Chinese comments in new Python logic where the user would benefit from JS-to-Python mapping or non-obvious flow explanation.
- Keep commits small and aligned to one task at a time.
- A task is not complete until the relevant tests pass.

## Superpowers Integration

Use this skill as the project adapter layer:

1. `pulse-auto-coder` decides what to do next.
2. `pulse-auto-coder` syncs references and task state.
3. `pulse-auto-coder` prepares a task-specific execution brief.
4. `superpowers:subagent-driven-development` executes the task by default.
5. `superpowers:executing-plans` is the fallback when the user wants inline execution.

In practice, the easiest control loop is:

1. Run `run_cycle.py`
2. Execute the recommended Superpowers skill using `07-execution-brief.md`
3. After tests pass, run `complete_task.py --next`
4. Repeat

Plan refresh policy:

- If spec changes only in non-critical areas, keep the current plan and continue.
- If spec changes in plan-critical areas, stop and refresh the plan with `superpowers:writing-plans`.
- `run_cycle.py` performs this check automatically before preparing execution.

Default policy:

- Prefer `superpowers:subagent-driven-development` when subagents are available.
- Use `superpowers:executing-plans` only when the user explicitly wants inline execution or task-by-task work in the current thread.

Generated execution brief:

- `docs/superpowers/runtime/pulse-auto-coder/07-execution-brief.md`

That brief is the handoff document between this skill and Superpowers.

## Recovery After Restart

Always start with:

```bash
python .codex/skills/pulse-auto-coder/scripts/run_cycle.py
```

That restores the schedule view, picks the first in-progress task or next pending task, and prepares a fresh Superpowers handoff.
