# AI Hotspot Aggregator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade AI & GitHub Pulse into a bilingual mixed-signal AI hotspot site with an aggregation pipeline, more sources, visible bookmarking, and a sectioned homepage.

**Architecture:** Extend the backend from source-specific in-memory feeds into a unified aggregation pipeline with per-source adapters, bilingual summary fields, scoring, dedupe, and section projection APIs. Keep the frontend visual language and `ux.md` intact while upgrading it to consume sectioned bilingual content and real bookmark/language controls.

**Tech Stack:** FastAPI, SQLAlchemy, Next.js 15, React 19, Playwright, Vitest, pytest, SQLite/PostgreSQL-compatible persistence

---

### Task 1: Expand The Unified Content Model

**Files:**
- Modify: `backend/app/models/item.py`
- Modify: `backend/app/schemas/item.py`
- Modify: `backend/app/services/feed_service.py`
- Modify: `backend/tests/test_feed_api.py`
- Modify: `backend/tests/test_ingest_pipeline.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_feed_items_expose_bilingual_fields(populated_client: TestClient) -> None:
    response = populated_client.get("/api/feed")
    item = response.json()["items"][0]
    assert "title_zh" in item
    assert "summary_zh" in item
    assert "section" in item
    assert "heat_score" in item


def test_ingest_persists_bilingual_payload_fields() -> None:
    item = ingest_item({...}, registry=registry, provider=provider)
    assert item["title_zh"]
    assert item["summary_zh"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_feed_api.py tests/test_ingest_pipeline.py -q`
Expected: FAIL because bilingual fields and section metadata do not exist yet.

- [ ] **Step 3: Write minimal implementation**

```python
class Item(Base):
    title_en: Mapped[str] = mapped_column(String(255), nullable=False)
    title_zh: Mapped[str] = mapped_column(String(255), nullable=False)
    summary_en: Mapped[str] = mapped_column(Text, nullable=False)
    summary_zh: Mapped[str] = mapped_column(Text, nullable=False)
    section: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    heat_score: Mapped[int] = mapped_column(Integer, default=0, index=True)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_feed_api.py tests/test_ingest_pipeline.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/models/item.py backend/app/schemas/item.py backend/app/services/feed_service.py backend/tests/test_feed_api.py backend/tests/test_ingest_pipeline.py
git commit -m "feat: expand item model for bilingual aggregation"
```

### Task 2: Add A Bilingual Summary Layer

**Files:**
- Modify: `backend/app/services/llm/provider.py`
- Modify: `backend/app/services/ingest.py`
- Add: `backend/app/services/llm/bilingual.py`
- Add: `backend/tests/test_bilingual_summary.py`

- [ ] **Step 1: Write the failing test**

```python
def test_bilingual_provider_returns_zh_and_en_summary() -> None:
    provider = FakeBilingualProvider()
    result = provider.summarize_bilingual("OpenAI launches...", "Body text")
    assert result["summary_zh"].startswith("中文")
    assert result["summary_en"].startswith("English")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_bilingual_summary.py -q`
Expected: FAIL because provider only supports a single-language summary.

- [ ] **Step 3: Write minimal implementation**

```python
class SummaryProvider:
    def summarize_bilingual(self, title: str, content: str) -> dict[str, str]:
        raise NotImplementedError
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_bilingual_summary.py tests/test_ingest_pipeline.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/llm/provider.py backend/app/services/llm/bilingual.py backend/app/services/ingest.py backend/tests/test_bilingual_summary.py
git commit -m "feat: add bilingual summary pipeline"
```

### Task 3: Build Adapter-Based Source Expansion

**Files:**
- Add: `backend/app/services/sources/base.py`
- Modify: `backend/app/services/sources/github.py`
- Modify: `backend/app/services/sources/arxiv.py`
- Modify: `backend/app/services/sources/hackernews.py`
- Add: `backend/app/services/sources/openai_blog.py`
- Add: `backend/app/services/sources/anthropic_blog.py`
- Add: `backend/app/services/sources/huggingface_papers.py`
- Add: `backend/app/services/sources/reddit.py`
- Add: `backend/app/services/sources/x.py`
- Modify: `backend/app/services/sync_service.py`
- Add: `backend/tests/test_source_adapters.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_sync_service_collects_all_enabled_adapters() -> None:
    adapters = list_enabled_adapters(settings)
    names = [adapter.source_name for adapter in adapters]
    assert "openai_blog" in names
    assert "reddit" in names
    assert "x" in names
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_source_adapters.py -q`
Expected: FAIL because new adapters and registry are missing.

- [ ] **Step 3: Write minimal implementation**

```python
class SourceAdapter(Protocol):
    source_name: str
    def fetch_raw_items(self) -> list[dict]: ...
    def is_enabled(self, settings: Settings) -> bool: ...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_source_adapters.py tests/test_feed_refresh_api.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/sources backend/app/services/sync_service.py backend/tests/test_source_adapters.py backend/tests/test_feed_refresh_api.py
git commit -m "feat: add adapter-based source expansion"
```

### Task 4: Add Heat Scoring, Dedupe, And Section Projection

**Files:**
- Add: `backend/app/services/scoring.py`
- Add: `backend/app/services/sections.py`
- Modify: `backend/app/services/feed_service.py`
- Modify: `backend/app/api/routes/feed.py`
- Add: `backend/tests/test_sections_api.py`
- Add: `backend/tests/test_scoring.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_sections_endpoint_groups_items_by_section(populated_client: TestClient) -> None:
    response = populated_client.get("/api/feed/sections")
    payload = response.json()
    assert "top_signals" in payload
    assert "news" in payload
    assert "community" in payload
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_sections_api.py tests/test_scoring.py -q`
Expected: FAIL because no section projection or heat scoring exists.

- [ ] **Step 3: Write minimal implementation**

```python
def compute_heat_score(item: dict[str, Any]) -> int:
    return source_weight + engagement_weight + recency_weight
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_sections_api.py tests/test_scoring.py tests/test_feed_api.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/scoring.py backend/app/services/sections.py backend/app/services/feed_service.py backend/app/api/routes/feed.py backend/tests/test_sections_api.py backend/tests/test_scoring.py
git commit -m "feat: add heat scoring and section projection"
```

### Task 5: Add Language-Aware Frontend State

**Files:**
- Modify: `web/lib/types.ts`
- Modify: `web/lib/api.ts`
- Add: `web/lib/i18n.ts`
- Modify: `web/app/page.tsx`
- Modify: `web/components/feed-shell.tsx`
- Modify: `web/components/header.tsx`
- Modify: `web/components/filter-bar.tsx`
- Add: `web/components/language-toggle.tsx`
- Add: `web/tests/language-toggle.test.tsx`
- Modify: `web/tests/feed-shell.test.tsx`

- [ ] **Step 1: Write the failing test**

```tsx
it("switches ui and content language together", async () => {
  render(<FeedShell ... />);
  await user.click(screen.getByRole("button", { name: "EN" }));
  expect(screen.getByRole("heading", { name: "Trending" })).toBeInTheDocument();
  expect(screen.getByText("English summary")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && pnpm test -- language-toggle`
Expected: FAIL because no language state or translations exist.

- [ ] **Step 3: Write minimal implementation**

```tsx
const dictionary = {
  zh: { myFeed: "我的订阅", trending: "热点" },
  en: { myFeed: "My Feed", trending: "Trending" }
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd web && pnpm test`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add web/lib/types.ts web/lib/api.ts web/lib/i18n.ts web/app/page.tsx web/components/feed-shell.tsx web/components/header.tsx web/components/filter-bar.tsx web/components/language-toggle.tsx web/tests/language-toggle.test.tsx web/tests/feed-shell.test.tsx
git commit -m "feat: add bilingual ui and content switching"
```

### Task 6: Upgrade Homepage Into A Sectioned Mixed-Signal Surface

**Files:**
- Modify: `web/components/feed-shell.tsx`
- Add: `web/components/sectioned-feed.tsx`
- Modify: `web/components/content-card.tsx`
- Modify: `web/components/sidebar.tsx`
- Modify: `web/components/stats-panel.tsx`
- Modify: `web/styles/globals.css`
- Add: `web/tests/sectioned-feed.test.tsx`
- Modify: `web/e2e/feed.spec.ts`

- [ ] **Step 1: Write the failing test**

```tsx
it("renders top signals and source sections", () => {
  render(<SectionedFeed ... />);
  expect(screen.getByText("Top Signals")).toBeInTheDocument();
  expect(screen.getByText("News")).toBeInTheDocument();
  expect(screen.getByText("Community")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && pnpm test -- sectioned-feed`
Expected: FAIL because homepage is still a flat grid.

- [ ] **Step 3: Write minimal implementation**

```tsx
<SectionedFeed
  topSignals={sections.topSignals}
  news={sections.news}
  papers={sections.papers}
  github={sections.github}
  community={sections.community}
/>
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd web && pnpm test && pnpm build`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add web/components/feed-shell.tsx web/components/sectioned-feed.tsx web/components/content-card.tsx web/components/sidebar.tsx web/components/stats-panel.tsx web/styles/globals.css web/tests/sectioned-feed.test.tsx web/e2e/feed.spec.ts
git commit -m "feat: add sectioned mixed-signal homepage"
```

### Task 7: Finish Bookmark Visibility And Folder UX

**Files:**
- Modify: `web/components/content-card.tsx`
- Modify: `web/components/sidebar.tsx`
- Modify: `web/components/feed-shell.tsx`
- Modify: `backend/app/services/bookmark_service.py`
- Modify: `backend/tests/test_bookmark_api.py`
- Modify: `web/tests/feed-shell.test.tsx`

- [ ] **Step 1: Write the failing tests**

```python
def test_bookmark_response_returns_folder_counts() -> None:
    ...
```

```tsx
it("shows a visible bookmark action in both languages", async () => {
  ...
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_bookmark_api.py -q && cd ../web && pnpm test`
Expected: FAIL because bookmark UX is not fully language-aware or always visible.

- [ ] **Step 3: Write minimal implementation**

```tsx
<button className="save-button save-button-prominent">收藏</button>
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_bookmark_api.py -q && cd ../web && pnpm test`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/bookmark_service.py backend/tests/test_bookmark_api.py web/components/content-card.tsx web/components/sidebar.tsx web/components/feed-shell.tsx web/tests/feed-shell.test.tsx
git commit -m "feat: improve bookmark visibility and folder ux"
```

### Task 8: Full Verification, Product Review, And Final Polish

**Files:**
- Modify: `README.md`
- Modify: `docs/runbook/local.md`
- Modify: `web/playwright.config.ts`
- Modify: `backend/tests/test_smoke_compose.py`
- Modify: `docs/superpowers/runtime/pulse-auto-coder/references/06-schedule.md`

- [ ] **Step 1: Write the failing verification checklist**

```text
Need all of these to pass:
- backend pytest
- web unit tests
- web build
- web e2e
- one live refresh call
```

- [ ] **Step 2: Run verification to expose failures**

Run:
`cd backend && python3 -m pytest -q`
`cd web && pnpm test`
`cd web && pnpm build`
`cd web && pnpm e2e`

Expected: Any remaining regressions are visible here.

- [ ] **Step 3: Fix final issues and capture product review**

```text
After tests pass, perform a product review:
- identify missing hotspot-site features
- choose at most 1-2 highest-value follow-up improvements
- implement only if they are clearly in-scope and testable
```

- [ ] **Step 4: Run final verification**

Run:
`cd backend && python3 -m pytest -q`
`cd web && pnpm test`
`cd web && pnpm build`
`cd web && pnpm e2e`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add README.md docs/runbook/local.md web/playwright.config.ts backend/tests/test_smoke_compose.py docs/superpowers/runtime/pulse-auto-coder/references/06-schedule.md
git commit -m "chore: verify bilingual hotspot aggregator"
```
