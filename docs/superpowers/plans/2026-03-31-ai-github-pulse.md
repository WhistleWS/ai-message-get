# AI & GitHub Pulse 实施计划

> **给执行型 worker：** 必须使用 `superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans`，按任务逐步实施。步骤使用复选框 `- [ ]` 追踪进度。

**目标：** 构建一个个人 AI 情报平台，UI 参考 Daily.dev，本地优先部署，通过 Cloudflare Tunnel 远程访问，并且每个功能模块都必须经过测试门禁。

**架构：** 前端用 Next.js 渲染信息流、归档、搜索和收藏界面。后端用 FastAPI 负责采集、归一化、摘要、搜索和持久化。Redis + Celery 处理后台任务，PostgreSQL 存储标准化内容和收藏文件夹，Cloudflare Tunnel 负责在不开放公网端口的情况下暴露本地服务。

**技术栈：** Next.js 15、Tailwind CSS、FastAPI、PostgreSQL、Redis、Celery、pgvector、Cloudflare Tunnel、Docker Compose、pytest、Vitest 或 React Testing Library、Playwright、GitHub Actions。

---

## 文件结构

- 创建 `docker-compose.yml` - 本地编排 Postgres、Redis、API 和 Web。
- 创建 `.env.example` - 本地配置样板。
- 创建 `backend/pyproject.toml` - Python 依赖、pytest 配置和任务脚本。
- 创建 `backend/app/main.py` - FastAPI 入口与路由注册。
- 创建 `backend/app/core/config.py` - 类型化配置与环境变量解析。
- 创建 `backend/app/core/db.py` - 数据库 session 和 engine 初始化。
- 创建 `backend/app/models/*.py` - items、folders、bookmarks、source capability 的 SQLAlchemy 模型。
- 创建 `backend/app/api/routes/*.py` - feed、archive、search、bookmarks、health 接口。
- 创建 `backend/app/services/*.py` - feed 组装、搜索、收藏、来源归一化服务。
- 创建 `backend/app/workers/*.py` - Celery app 和采集/摘要任务。
- 创建 `backend/tests/*.py` - 后端单测和 API 测试。
- 创建 `web/package.json` - Next.js 工作区和测试脚本。
- 创建 `web/app/layout.tsx` - 全局壳和 metadata。
- 创建 `web/app/page.tsx` - 信息流首页。
- 创建 `web/app/archive/[date]/page.tsx` - 归档路由。
- 创建 `web/components/*.tsx` - 侧边栏、头部、视图切换、卡片、筛选器和统计面板。
- 创建 `web/lib/*.ts` - API 客户端和数据映射。
- 创建 `web/tests/*.tsx` 或 `web/e2e/*.spec.ts` - UI 和集成测试。
- 创建 `.github/workflows/ci.yml` - 持续验证。
- 更新 `README.md` - 本地启动、远程访问和测试说明。

## 范围检查

这个计划只覆盖一个产品边界：一个个人情报平台。它没有拆成多个 spec，因为 UI 和数据模型层耦合较紧，但实现任务仍然足够独立，可以单独交付和验证。

### 任务 1：工作区初始化与运行壳

**Files:**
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

- [ ] **步骤 1：先写失败的后端健康检查测试**

```python
from fastapi.testclient import TestClient
from app.main import app

def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "ai-github-pulse"}
```

- [ ] **步骤 2：运行测试，确认它会失败**

Run: `cd backend && pytest tests/test_health.py -v`
预期：失败，因为 `app.main` 或 `/health` 还不存在。

- [ ] **步骤 3：写最小可运行的应用壳和配置**

```python
# backend/app/main.py
from fastapi import FastAPI

app = FastAPI(title="AI & GitHub Pulse")

@app.get("/health")
def health():
    return {"status": "ok", "service": "ai-github-pulse"}
```

```python
# backend/app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "AI & GitHub Pulse"
    environment: str = "local"
    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/pulse"
    redis_url: str = "redis://redis:6379/0"
```

```python
# backend/app/core/db.py
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass
```

```ts
// web/tests/smoke.test.tsx
import { render, screen } from "@testing-library/react";
import HomePage from "@/app/page";

it("renders the product shell", () => {
  render(<HomePage />);
  expect(screen.getByText("My Feed")).toBeInTheDocument();
});
```

- [ ] **步骤 4：运行测试，确认通过**

Run:
- `cd backend && pytest tests/test_health.py -v`
- `cd web && pnpm test -- --runInBand tests/smoke.test.tsx`

预期：两项都通过。

- [ ] **步骤 5：提交初始化层**

```bash
git add docker-compose.yml .env.example backend web README.md
git commit -m "chore: bootstrap local-first workspace"
```

### 任务 2：标准数据模型与读取 API

**Files:**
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

- [ ] **步骤 1：先写失败的 feed API 测试**

```python
def test_feed_filters_by_source(client):
    response = client.get("/api/feed?source=github")
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) > 0
    assert all(item["source"] == "github" for item in items)
```

- [ ] **步骤 2：运行 API 测试套件，确认失败**

Run: `cd backend && pytest tests/test_feed_api.py tests/test_archive_api.py tests/test_search_api.py tests/test_bookmark_api.py -v`
预期：失败，因为路由和持久化还没实现。

- [ ] **步骤 3：实现最小模型和路由层**

```python
# backend/app/models/item.py
from app.core.db import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Text, DateTime, func

class Item(Base):
    __tablename__ = "items"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String, nullable=False, index=True)
    url: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())
```

```python
# backend/app/api/routes/feed.py
@router.get("/api/feed")
def get_feed(source: str | None = None, sort: str = "newest"):
    return {"items": feed_service.list_items(source=source, sort=sort)}
```

```python
# backend/app/api/routes/search.py
@router.get("/api/search")
def search(q: str):
    return {"items": search_service.search(q)}
```

```python
# backend/app/api/routes/bookmarks.py
@router.post("/api/bookmarks/{item_id}")
def bookmark_item(item_id: str):
    return bookmark_service.add(item_id)
```

- [ ] **步骤 4：反复运行 API 测试，直到通过**

Run: `cd backend && pytest tests/test_feed_api.py tests/test_archive_api.py tests/test_search_api.py tests/test_bookmark_api.py -v`
预期：通过，包含 archive 按日期过滤和 bookmark 文件夹持久化。

- [ ] **步骤 5：提交数据层**

```bash
git add backend/app/models backend/app/schemas backend/app/api backend/app/services backend/tests
git commit -m "feat: add canonical content model and read APIs"
```

### 任务 3：采集管线、来源能力矩阵与摘要

**Files:**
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

- [ ] **步骤 1：先写失败的来源注册测试**

```python
def test_source_registry_labels_public_sources():
    registry = SourceRegistry()
    assert registry.classify("github") == "official_api"
    assert registry.classify("arxiv") == "rss_or_public"
    assert registry.classify("twitter") == "unstable_or_restricted"
```

- [ ] **步骤 2：运行注册表和管线测试，确认失败**

Run: `cd backend && pytest tests/test_source_registry.py tests/test_ingest_pipeline.py tests/test_summary_provider.py -v`
预期：失败，因为注册表、worker 和 provider 抽象还不存在。

- [ ] **步骤 3：实现最小采集与摘要边界**

```python
# backend/app/services/sources/registry.py
class SourceRegistry:
    def classify(self, source: str) -> str:
        if source in {"github", "arxiv", "hackernews"}:
            return "official_api"
        if source in {"reddit", "blog", "rss"}:
            return "rss_or_public"
        return "unstable_or_restricted"
```

```python
# backend/app/services/llm/provider.py
class SummaryProvider:
    def summarize(self, title: str, content: str) -> str:
        raise NotImplementedError
```

```python
# backend/app/services/ingest.py
def ingest_item(raw: dict, registry: SourceRegistry, provider: SummaryProvider | None = None) -> dict:
    item = normalize(raw)
    if should_summarize(item) and provider:
        item["summary"] = provider.summarize(item["title"], item["content"])
    return persist(item)
```

```python
# backend/app/workers/tasks.py
@celery_app.task
def sync_source(source_name: str):
    return ingest_source(source_name)
```

- [ ] **步骤 4：运行采集测试，直到通过**

Run: `cd backend && pytest tests/test_source_registry.py tests/test_ingest_pipeline.py tests/test_summary_provider.py -v`
预期：通过，其中要验证硬核内容会调用摘要 provider，普通内容不会。

- [ ] **步骤 5：提交管线**

```bash
git add backend/app/services backend/app/workers backend/tests
git commit -m "feat: add ingestion and summary pipeline"
```

### 任务 4：Daily.dev 风格前端壳

**Files:**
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

- [ ] **步骤 1：先写失败的 UI 测试**

```tsx
import { render, screen } from "@testing-library/react";
import Sidebar from "@/components/sidebar";
import ContentCard from "@/components/content-card";

it("renders Daily.dev-like navigation", () => {
  render(<Sidebar />);
  expect(screen.getByText("My Feed")).toBeInTheDocument();
  expect(screen.getByText("Trending")).toBeInTheDocument();
});

it("renders a unified content card", () => {
  render(
    <ContentCard
      title="Scaling laws for agent memory"
      source="arxiv"
      summary="Studies memory tradeoffs for long-running agents."
      tags={["LLM", "Memory"]}
    />
  );
  expect(screen.getByText("Scaling laws for agent memory")).toBeInTheDocument();
  expect(screen.getByText("Studies memory tradeoffs for long-running agents.")).toBeInTheDocument();
});
```

- [ ] **步骤 2：运行 UI 测试，确认失败**

Run: `cd web && pnpm test -- --runInBand tests/sidebar.test.tsx tests/card.test.tsx tests/view-toggle.test.tsx`
预期：失败，因为壳组件还没实现。

- [ ] **步骤 3：实现最小 Daily.dev 风格壳**

```tsx
// web/components/sidebar.tsx
export function Sidebar() {
  return (
    <aside>
      <nav>
        <a href="/">My Feed</a>
        <a href="/trending">Trending</a>
        <a href="/recent">Recent</a>
      </nav>
    </aside>
  );
}
```

```tsx
// web/components/content-card.tsx
export function ContentCard({ title, summary, source, tags }) {
  return (
    <article>
      <header>{source}</header>
      <h2>{title}</h2>
      <p>{summary}</p>
      <footer>{tags.map((tag) => <span key={tag}>{tag}</span>)}</footer>
    </article>
  );
}
```

```tsx
// web/components/view-toggle.tsx
export function ViewToggle({ value, onChange }) {
  return (
    <button onClick={() => onChange(value === "grid" ? "list" : "grid")}>
      {value === "grid" ? "Grid" : "List"}
    </button>
  );
}
```

- [ ] **步骤 4：运行 UI 测试，直到通过**

Run: `cd web && pnpm test -- --runInBand tests/sidebar.test.tsx tests/card.test.tsx tests/view-toggle.test.tsx`
预期：通过，首页能渲染侧边栏、头部控制和支持 Grid/List 切换的信息流区域。

- [ ] **步骤 5：提交 UI 壳**

```bash
git add web/app web/components web/lib web/tests
git commit -m "feat: add Daily.dev-inspired feed shell"
```

### 任务 5：本地部署、远程访问与验证门禁

**Files:**
- Create `.github/workflows/ci.yml`
- Update `docker-compose.yml`
- Create `backend/tests/test_smoke_compose.py`
- Create `web/e2e/feed.spec.ts`
- Create `README.md`
- Create `docs/runbook/local.md`
- Create `docs/runbook/cloudflare-tunnel.md`

- [ ] **步骤 1：先写失败的端到端冒烟测试**

```python
def test_compose_healthcheck():
    response = requests.get("http://localhost:8000/health", timeout=5)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
```

```ts
import { test, expect } from "@playwright/test";

test("home page shows the feed shell", async ({ page }) => {
  await page.goto("http://localhost:3000");
  await expect(page.getByText("My Feed")).toBeVisible();
  await expect(page.getByText("Trending")).toBeVisible();
});
```

- [ ] **步骤 2：运行完整验证套件，确认失败**

Run:
- `cd backend && pytest tests/test_smoke_compose.py -v`
- `cd web && pnpm test`
- `cd web && pnpm playwright test`

预期：失败，直到 compose 连接、测试脚本和浏览器配置都补齐。

- [ ] **步骤 3：接通运行时、CI 和运行手册**

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
      - run: cd backend && pytest
      - run: cd web && pnpm test
```

```md
# docs/runbook/cloudflare-tunnel.md
1. Start the local stack with Docker Compose.
2. Authenticate Cloudflare Tunnel.
3. Map the tunnel hostname to the web service.
4. Keep the origin private; do not expose ports publicly.
```

- [ ] **步骤 4：运行完整验证套件，直到通过**

Run:
- `docker compose up -d`
- `cd backend && pytest`
- `cd web && pnpm test`
- `cd web && pnpm playwright test`

预期：通过，本地栈可访问，浏览器测试能验证 Daily.dev 风格的壳。

- [ ] **步骤 5：提交发布门禁**

```bash
git add .github/workflows docker-compose.yml backend/tests web/e2e README.md docs/runbook
git commit -m "chore: add deployment and verification gate"
```

## 自检

### 覆盖检查
- 本地优先运行与远程访问：任务 1 和任务 5
- 核心数据模型和 API：任务 2
- 数据源能力矩阵和摘要策略：任务 3
- Daily.dev 风格 UI：任务 4
- 测试门禁：任务 1 到任务 5
- GitHub 追踪和可重复交付：任务 1 和任务 5
- 当前版本无登录，未来多用户支持已在 schema 里预留：任务 2 和 spec 对齐说明

### 占位符检查
- 计划正文中没有 "TBD"、"TODO" 或 "implement later" 这类占位语。
- 每个任务都写了精确文件路径和具体测试命令。
- 每个会改代码的步骤都给了具体代码，说明实现形状。

### 类型一致性
- `SummaryProvider`、`SourceRegistry`、`ingest_item`、`health`、`Sidebar`、`ContentCard` 和 `ViewToggle` 都在后续引用前先定义了。
- API 路由名、archive 路径名和测试文件名在各任务之间保持一致。
