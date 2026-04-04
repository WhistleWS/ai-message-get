# Digest Section Order Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the digest page render sections in the order `community -> github -> news -> papers`, with digest-only per-section limits of `6 / 4 / 5 / 3`.

**Architecture:** Keep all ordering and slicing logic inside `backend/app/services/digest_service.py` so the digest API expresses the editorial structure directly. The frontend remains a pure renderer of backend section order and item lists.

**Tech Stack:** FastAPI, SQLAlchemy, pytest, Next.js, Vitest

---

### Task 1: Lock the digest API behavior with failing tests

**Files:**
- Modify: `backend/tests/test_daily_digest_api.py`

- [ ] **Step 1: Write the failing test**

```python
def test_daily_digest_orders_sections_and_limits_items(client, monkeypatch) -> None:
    ...
    response = client.get("/api/digest/today?lang=zh")
    payload = response.json()
    assert [section["key"] for section in payload["sections"]] == ["community", "github", "news", "papers"]
    assert payload["sections"][0]["count"] == 7
    assert len(payload["sections"][0]["items"]) == 6
    assert payload["sections"][2]["count"] == 6
    assert len(payload["sections"][2]["items"]) == 5
    assert payload["sections"][3]["count"] == 4
    assert len(payload["sections"][3]["items"]) == 3
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest backend/tests/test_daily_digest_api.py -q`
Expected: FAIL because sections are still emitted in the old order and with the old item cap.

- [ ] **Step 3: Write minimal implementation**

```python
DIGEST_SECTION_ORDER = ["community", "github", "news", "papers"]
DIGEST_SECTION_ITEM_LIMITS = {"community": 6, "github": 4, "news": 5, "papers": 3}
...
for key in DIGEST_SECTION_ORDER:
    bucket = buckets.get(key, [])
    ...
    for item in bucket[: DIGEST_SECTION_ITEM_LIMITS[key]]:
        ...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest backend/tests/test_daily_digest_api.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/digest_service.py backend/tests/test_daily_digest_api.py
git commit -m "feat: order digest sections by editorial priority"
```

### Task 2: Verify the digest page respects backend order

**Files:**
- Modify: `web/tests/daily-digest-page.test.tsx`

- [ ] **Step 1: Write the failing test**

```tsx
it("renders digest sections in backend-provided order", () => {
  render(<DailyDigestPage digest={digest} locale="zh" bookmarkedIds={new Set()} savingId={null} />);
  const headings = screen.getAllByText(/社区|GitHub|资讯|论文/).map((node) => node.textContent);
  expect(headings.slice(0, 4)).toEqual(["社区", "GitHub", "资讯", "论文"]);
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && pnpm test -- --runInBand tests/daily-digest-page.test.tsx`
Expected: FAIL until the fixture is updated to reflect digest API ordering.

- [ ] **Step 3: Write minimal implementation**

```tsx
const digest = {
  ...,
  sections: [
    { key: "community", ... },
    { key: "github", ... },
    { key: "news", ... },
    { key: "papers", ... },
  ],
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd web && pnpm test -- --runInBand tests/daily-digest-page.test.tsx`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add web/tests/daily-digest-page.test.tsx
git commit -m "test: cover digest section ordering"
```

### Task 3: Full verification

**Files:**
- Modify: none

- [ ] **Step 1: Run backend tests**

Run: `python3 -m pytest backend/tests -q`
Expected: PASS

- [ ] **Step 2: Run frontend tests**

Run: `cd web && pnpm test`
Expected: PASS

- [ ] **Step 3: Run production build**

Run: `cd web && pnpm build`
Expected: PASS

- [ ] **Step 4: Run e2e**

Run: `cd web && pnpm e2e`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git status --short
```
