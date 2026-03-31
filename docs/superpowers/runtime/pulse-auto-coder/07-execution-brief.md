# Execution Brief

## Task

- Task ID: `P5-T1`
- Status: `not_started`
- Title: 本地部署、远程访问与验证门禁
- Phase: `P5` Delivery and Verification

## Recommended Superpowers Skill

- Mode: `Subagent-Driven`
- Use: `superpowers:subagent-driven-development`

## Plan Source

- `/Users/whistle/Desktop/cws/vue2.0/ai-message-get/docs/superpowers/plans/2026-03-31-ai-github-pulse.md`

## Files In Scope

- Create `.github/workflows/ci.yml`
- Update `docker-compose.yml`
- Create `backend/tests/test_smoke_compose.py`
- Create `web/e2e/feed.spec.ts`
- Create `README.md`
- Create `docs/runbook/local.md`
- Create `docs/runbook/cloudflare-tunnel.md`

## Steps

- P5-T1-S1 [not_started] 先写失败的端到端冒烟测试
- P5-T1-S2 [not_started] 运行完整验证套件，确认失败
- P5-T1-S3 [not_started] 接通运行时、CI 和运行手册
- P5-T1-S4 [not_started] 运行完整验证套件，直到通过
- P5-T1-S5 [not_started] 提交发布门禁

## References To Read

- `docs/superpowers/runtime/pulse-auto-coder/references/01-overview.md`
- `docs/superpowers/runtime/pulse-auto-coder/references/03-ui.md`
- `docs/superpowers/runtime/pulse-auto-coder/references/04-architecture.md`
- `docs/superpowers/runtime/pulse-auto-coder/references/05-testing.md`
- `docs/superpowers/runtime/pulse-auto-coder/references/06-schedule.md`

## Execution Rules

- Read the task-specific references first.
- Treat the plan and spec as the source of truth.
- Keep the task scope tight.
- Run the relevant tests before marking the task done.
- After finishing, update the task status with:

```bash
python .codex/skills/pulse-auto-coder/scripts/query_tasks.py --set P5-T1 done
```
