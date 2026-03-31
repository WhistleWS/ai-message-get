# Schedule

Task status markers:

- `[ ]` not started
- `[~]` in progress
- `[x]` completed

## P1 - Foundation

| ID | Status | Task |
| --- | --- | --- |
- [x] P1-T1 | 工作区初始化与运行壳 |

### P1-T1 工作区初始化与运行壳

Files:
- Create `docker-compose.yml`
- Create `.env.example`
- Create `backend/pyproject.toml`
- Create `backend/app/main.py`
- Create `backend/app/core/config.py`
- Create `backend/app/core/db.py`
- Create `web/package.json`
- Create `web/app/layout.tsx`
- Create `web/app/page.tsx`
- Create `web/styles/globals.css`
- Create `backend/tests/test_health.py`
- Create `web/tests/smoke.test.tsx`

Steps:
- [x] P1-T1-S1 先写失败的后端健康检查测试
- [x] P1-T1-S2 运行测试，确认它会失败
- [x] P1-T1-S3 写最小可运行的应用壳和配置
- [x] P1-T1-S4 运行测试，确认通过
- [x] P1-T1-S5 提交初始化层

## P2 - Core Data APIs

| ID | Status | Task |
| --- | --- | --- |
- [x] P2-T1 | 标准数据模型与读取 API |

### P2-T1 标准数据模型与读取 API

Files:
- Create `backend/app/models/item.py`
- Create `backend/app/models/folder.py`
- Create `backend/app/models/bookmark.py`
- Create `backend/app/models/source_capability.py`
- Create `backend/app/schemas/item.py`
- Create `backend/app/schemas/feed.py`
- Create `backend/app/api/routes/feed.py`
- Create `backend/app/api/routes/archive.py`
- Create `backend/app/api/routes/search.py`
- Create `backend/app/api/routes/bookmarks.py`
- Create `backend/app/services/feed_service.py`
- Create `backend/app/services/search_service.py`
- Create `backend/app/services/bookmark_service.py`
- Create `backend/tests/test_feed_api.py`
- Create `backend/tests/test_archive_api.py`
- Create `backend/tests/test_search_api.py`
- Create `backend/tests/test_bookmark_api.py`

Steps:
- [x] P2-T1-S1 先写失败的 feed API 测试
- [x] P2-T1-S2 运行 API 测试套件，确认失败
- [x] P2-T1-S3 实现最小模型和路由层
- [x] P2-T1-S4 反复运行 API 测试，直到通过
- [x] P2-T1-S5 提交数据层

## P3 - Ingestion and Summary

| ID | Status | Task |
| --- | --- | --- |
- [x] P3-T1 | 采集管线、来源能力矩阵与摘要 |

### P3-T1 采集管线、来源能力矩阵与摘要

Files:
- Create `backend/app/services/sources/registry.py`
- Create `backend/app/services/sources/github.py`
- Create `backend/app/services/sources/arxiv.py`
- Create `backend/app/services/sources/hackernews.py`
- Create `backend/app/services/llm/provider.py`
- Create `backend/app/services/ingest.py`
- Create `backend/app/workers/celery_app.py`
- Create `backend/app/workers/tasks.py`
- Create `backend/tests/test_source_registry.py`
- Create `backend/tests/test_ingest_pipeline.py`
- Create `backend/tests/test_summary_provider.py`

Steps:
- [x] P3-T1-S1 先写失败的来源注册测试
- [x] P3-T1-S2 运行注册表和管线测试，确认失败
- [x] P3-T1-S3 实现最小采集与摘要边界
- [x] P3-T1-S4 运行采集测试，直到通过
- [x] P3-T1-S5 提交管线

## P4 - Frontend Shell

| ID | Status | Task |
| --- | --- | --- |
- [x] P4-T1 | Daily.dev 风格前端壳 |

### P4-T1 Daily.dev 风格前端壳

Files:
- Create `web/app/layout.tsx`
- Create `web/app/page.tsx`
- Create `web/app/archive/[date]/page.tsx`
- Create `web/components/sidebar.tsx`
- Create `web/components/header.tsx`
- Create `web/components/view-toggle.tsx`
- Create `web/components/content-card.tsx`
- Create `web/components/stats-panel.tsx`
- Create `web/components/filter-bar.tsx`
- Create `web/lib/api.ts`
- Create `web/lib/types.ts`
- Create `web/tests/sidebar.test.tsx`
- Create `web/tests/card.test.tsx`
- Create `web/tests/view-toggle.test.tsx`

Steps:
- [x] P4-T1-S1 先写失败的 UI 测试
- [x] P4-T1-S2 运行 UI 测试，确认失败
- [x] P4-T1-S3 实现最小 Daily.dev 风格壳
- [x] P4-T1-S4 运行 UI 测试，直到通过
- [x] P4-T1-S5 提交 UI 壳

## P5 - Delivery and Verification

| ID | Status | Task |
| --- | --- | --- |
- [~] P5-T1 | 本地部署、远程访问与验证门禁 |

### P5-T1 本地部署、远程访问与验证门禁

Files:
- Create `.github/workflows/ci.yml`
- Update `docker-compose.yml`
- Create `backend/tests/test_smoke_compose.py`
- Create `web/e2e/feed.spec.ts`
- Create `README.md`
- Create `docs/runbook/local.md`
- Create `docs/runbook/cloudflare-tunnel.md`

Steps:
- [x] P5-T1-S1 先写失败的端到端冒烟测试
- [x] P5-T1-S2 运行完整验证套件，确认失败
- [x] P5-T1-S3 接通运行时、CI 和运行手册
- [x] P5-T1-S4 运行完整验证套件，直到通过
- [ ] P5-T1-S5 提交发布门禁
