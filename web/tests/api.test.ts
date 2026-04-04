import { beforeEach, describe, expect, it, vi } from "vitest";

import { bookmarkItem, fetchDailyDigest, fetchRefreshStatus, fetchSourceStatus, refreshFeed, mapBackendItem } from "@/lib/api";

beforeEach(() => {
  vi.restoreAllMocks();
});

describe("mapBackendItem", () => {
  it("maps backend payloads into feed cards", () => {
    const item = mapBackendItem({
      id: "gh-1",
      title: "example/repo",
      summary: "A useful GitHub repository.",
      source: "github",
      category: "repository",
      url: "https://github.com/example/repo",
      score: 1200,
      published_at: "2026-04-02T09:00:00"
    });

    expect(item.id).toBe("gh-1");
    expect(item.meta.en).toContain("1200");
    expect(item.tags).toContain("github");
    expect(item.tags).toContain("repository");
  });
});

describe("api helpers", () => {
  it("refreshes the feed through the backend endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ ingested: 5, total_items: 42 })
    });
    global.fetch = fetchMock as typeof fetch;

    await expect(refreshFeed()).resolves.toEqual({ ingested: 5, totalItems: 42 });
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/feed/refresh",
      expect.objectContaining({ method: "POST" })
    );
  });

  it("reads source status from the status endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        sources: [
          {
            source: "github",
            section: "github",
            source_kind: "rss",
            enabled: true,
            auth_required: false,
            last_error: null
          }
        ]
      })
    });
    global.fetch = fetchMock as typeof fetch;

    await expect(fetchSourceStatus()).resolves.toEqual([
      {
        source: "github",
        section: "github",
        sourceKind: "rss",
        enabled: true,
        authRequired: false,
        lastError: null
      }
    ]);
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/sources/status",
      expect.objectContaining({ cache: "no-store" })
    );
  });

  it("reads refresh status and recent runs", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        last_refresh_at: "2026-04-04T08:00:00",
        runs: [
          {
            trigger: "scheduled",
            status: "success",
            ingested: 12,
            started_at: "2026-04-04T08:00:00",
            finished_at: "2026-04-04T08:00:04",
            error: null
          }
        ]
      })
    });
    global.fetch = fetchMock as typeof fetch;

    await expect(fetchRefreshStatus()).resolves.toEqual({
      lastRefreshAt: "2026-04-04T08:00:00",
      runs: [
        {
          trigger: "scheduled",
          status: "success",
          ingested: 12,
          startedAt: "2026-04-04T08:00:00",
          finishedAt: "2026-04-04T08:00:04",
          error: null
        }
      ]
    });
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/feed/status",
      expect.objectContaining({ cache: "no-store" })
    );
  });

  it("reads the daily digest payload", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        digest_date: "2026-04-04",
        title: "每日 AI 摘要 · 2026-04-04",
        summary: "今日共汇总 3 条新信号。",
        title_en: "Daily AI Brief · 2026-04-04",
        title_zh: "每日 AI 摘要 · 2026-04-04",
        summary_en: "Collected 3 fresh signals.",
        summary_zh: "今日共汇总 3 条新信号。",
        detail_summary: "Today moved across news and GitHub.",
        highlights: ["OpenAI 发布说明登上 HN"],
        highlights_en: ["OpenAI release note lands on HN"],
        highlights_zh: ["OpenAI 发布说明登上 HN"],
        sources: [{ key: "github", label: "GitHub Trending", count: 2 }],
        sections: [
          {
            key: "github",
            title: "GitHub",
            summary: "GitHub is driving today's conversation.",
            count: 1,
            items: [
              {
                id: "gh-1",
                title: "Example repo",
                summary: "A useful repo",
                source: "github",
                source_label: "GitHub Trending",
                url: "https://github.com/example/repo",
                published_at: "2026-04-04T08:00:00"
              }
            ]
          }
        ],
        item_count: 3,
        source_count: 2
      })
    });
    global.fetch = fetchMock as typeof fetch;

    await expect(fetchDailyDigest("zh")).resolves.toEqual({
      digestDate: "2026-04-04",
      title: "每日 AI 摘要 · 2026-04-04",
      summary: "今日共汇总 3 条新信号。",
      titleEn: "Daily AI Brief · 2026-04-04",
      titleZh: "每日 AI 摘要 · 2026-04-04",
      summaryEn: "Collected 3 fresh signals.",
      summaryZh: "今日共汇总 3 条新信号。",
      detailSummary: "Today moved across news and GitHub.",
      highlights: ["OpenAI 发布说明登上 HN"],
      highlightsEn: ["OpenAI release note lands on HN"],
      highlightsZh: ["OpenAI 发布说明登上 HN"],
      sources: [{ key: "github", label: "GitHub Trending", count: 2 }],
      sections: [
        {
          key: "github",
          title: "GitHub",
          summary: "GitHub is driving today's conversation.",
          count: 1,
          items: [
            {
              id: "gh-1",
              title: "Example repo",
              summary: "A useful repo",
              source: "github",
              sourceLabel: "GitHub Trending",
              url: "https://github.com/example/repo",
              publishedAt: "2026-04-04T08:00:00"
            }
          ]
        }
      ],
      itemCount: 3,
      sourceCount: 2
    });
  });

  it("posts bookmarks to the requested folder", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => ({}) });
    global.fetch = fetchMock as typeof fetch;

    await bookmarkItem("gh-1", "LLM");

    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/bookmarks/gh-1?folder=LLM",
      expect.objectContaining({ method: "POST" })
    );
  });
});
