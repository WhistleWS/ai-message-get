# Testing and Acceptance

## 风险与约束

- LLM API 成本会随着内容量增长而上升，必须保留降级策略
- 数据源的反爬和接口变更会影响采集稳定性，需要任务重试和失败隔离
- 部分平台的抓取边界不可控，必须接受“覆盖不完整”并通过多源冗余补齐，而不是依赖绕过限制
- Cloudflare Tunnel 适合个人访问，但如果未来要公开给更多人用，需要重新评估入口策略和鉴权
- Git 历史是产品可追踪性的一部分，提交必须保持小而清晰，避免把采集、摘要、UI 和部署改动混在一次提交里
- 没有测试通过的模块不能进入完成状态，即使功能看起来可用也只能算未验收

## 最终建议

当前最佳路线是：

- 本地起服务
- Cloudflare Tunnel 做远程访问
- PostgreSQL 作为核心数据层
- FastAPI 作为业务 API
- Next.js 作为展示层
- Redis + Celery 处理异步任务
- 外部 API 优先做摘要
- GitHub 作为远程仓库与变更追踪中心
- 为每个模块建立测试、验证和验收门槛

这套方案能在成本、扩展性和开发速度之间保持平衡，适合作为个人长期跟进 AI 进程的平台底座。

## Plan Test Commands

Run: `cd backend && pytest tests/test_health.py -v`
- `cd backend && pytest tests/test_health.py -v`
- `cd web && pnpm test -- --runInBand tests/smoke.test.tsx`
Run: `cd backend && pytest tests/test_feed_api.py tests/test_archive_api.py tests/test_search_api.py tests/test_bookmark_api.py -v`
Run: `cd backend && pytest tests/test_feed_api.py tests/test_archive_api.py tests/test_search_api.py tests/test_bookmark_api.py -v`
Run: `cd backend && pytest tests/test_source_registry.py tests/test_ingest_pipeline.py tests/test_summary_provider.py -v`
Run: `cd backend && pytest tests/test_source_registry.py tests/test_ingest_pipeline.py tests/test_summary_provider.py -v`
Run: `cd web && pnpm test -- --runInBand tests/sidebar.test.tsx tests/card.test.tsx tests/view-toggle.test.tsx`
Run: `cd web && pnpm test -- --runInBand tests/sidebar.test.tsx tests/card.test.tsx tests/view-toggle.test.tsx`
- `cd backend && pytest tests/test_smoke_compose.py -v`
- `cd web && pnpm test`
- `cd web && pnpm playwright test`
- `cd backend && pytest`
- `cd web && pnpm test`
- `cd web && pnpm playwright test`
