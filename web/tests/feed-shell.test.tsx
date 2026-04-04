import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";

import FeedShell from "@/components/feed-shell";

const mockPush = vi.fn();
const mockRefresh = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: mockPush, refresh: mockRefresh })
}));

beforeEach(() => {
  mockPush.mockReset();
  mockRefresh.mockReset();
  const storage = new Map<string, string>();
  Object.defineProperty(window, "localStorage", {
    configurable: true,
    value: {
      getItem: (key: string) => storage.get(key) ?? null,
      setItem: (key: string, value: string) => storage.set(key, value),
      removeItem: (key: string) => storage.delete(key),
      clear: () => storage.clear()
    }
  });
  delete document.documentElement.dataset.theme;
  global.fetch = vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input);
    if (url.endsWith("/api/sources/status")) {
      return {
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
            },
            {
              source: "x",
              section: "community",
              source_kind: "api",
              enabled: false,
              auth_required: true,
              last_error: null
            }
          ]
        })
      } as Response;
    }

    if (url.endsWith("/api/feed/status")) {
      return {
        ok: true,
        json: async () => ({
          last_refresh_at: "2026-04-04T08:00:00",
          runs: [
            {
              trigger: "scheduled",
              status: "success",
              ingested: 12,
              started_at: "2026-04-04T08:00:00",
              finished_at: "2026-04-04T08:00:05",
              error: null
            },
            {
              trigger: "manual",
              status: "success",
              ingested: 3,
              started_at: "2026-04-03T20:00:00",
              finished_at: "2026-04-03T20:00:03",
              error: null
            }
          ]
        })
      } as Response;
    }

    if (url.includes("/api/digest/today")) {
      return {
        ok: true,
        json: async () => ({
          digest_date: "2026-04-04",
          title: "每日 AI 摘要 · 2026-04-04",
          summary: "今日共汇总 12 条新信号，重点来源包括 github、arxiv、hackernews。",
          title_en: "Daily AI Brief · 2026-04-04",
          title_zh: "每日 AI 摘要 · 2026-04-04",
          summary_en: "Collected 12 fresh signals across github, arxiv, and hackernews.",
          summary_zh: "今日共汇总 12 条新信号，重点来源包括 github、arxiv、hackernews。",
          detail_summary: "今天的信号主要由 GitHub、ArXiv 和 Hacker News 共同驱动，GitHub 新项目和模型定价变化是两个最明显的焦点。",
          highlights: ["GitHub 热榜出现新的 agent 项目", "OpenAI 发布说明登上 HN"],
          highlights_en: ["A new agent project entered GitHub trending", "OpenAI release note lands on HN"],
          highlights_zh: ["GitHub 热榜出现新的 agent 项目", "OpenAI 发布说明登上 HN"],
          sources: [
            { key: "github", label: "GitHub 热榜", count: 4 },
            { key: "arxiv", label: "ArXiv 论文", count: 3 }
          ],
          sections: [
            {
              key: "github",
              title: "GitHub",
              summary: "GitHub 方向今天集中在 agent 和工程化工具。",
              count: 1,
              items: [
                {
                  id: "gh-1",
                  title: "GitHub 热榜出现新的 agent 项目",
                  summary: "这个项目在热榜快速上升，围绕 agent workflow 展开。",
                  source: "github",
                  source_label: "GitHub 热榜",
                  url: "https://github.com/example/repo",
                  published_at: "2026-04-04T08:00:00"
                }
              ]
            }
          ],
          item_count: 12,
          source_count: 3
        })
      } as Response;
    }

    if (url.includes("/api/bookmarks/")) {
      return {
        ok: true,
        json: async () => ({ item_id: "gh-1", folder: "LLM", bookmarked: true })
      } as Response;
    }

    if (url.endsWith("/api/feed/refresh")) {
      return {
        ok: true,
        json: async () => ({ ingested: 3, total_items: 9 })
      } as Response;
    }

    throw new Error(`Unexpected fetch request: ${url}`);
  }) as typeof fetch;
});

it("persists the selected theme on the document root", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 0
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  await user.click(await screen.findByRole("button", { name: "主题 深海蓝" }));

  expect(document.documentElement.dataset.theme).toBe("ocean");
  expect(window.localStorage.getItem("pulse-theme")).toBe("ocean");
});

it("saves a card into the selected folder", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[
        { id: "llm", name: "LLM", count: 2 },
        { id: "research", name: "Research", count: 1 }
      ]}
      initialDigest={null}
      initialItems={[
        {
          id: "gh-1",
          source: "github",
          sourceLabel: { en: "GitHub", zh: "GitHub" },
          title: { en: "Example repo", zh: "示例仓库" },
          summary: { en: "A useful GitHub repository.", zh: "一个有用的 GitHub 仓库。" },
          tags: ["github", "repository"],
          meta: { en: "1200 score", zh: "1200 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T09:00:00",
          url: "https://github.com/example/repo",
          bookmarked: false,
          section: "github",
          score: 1200
        }
      ]}
      initialStats={{
        todayItems: 1,
        totalItems: 1,
        bookmarks: 0,
        sources: 1
      }}
      initialQuery={{
        q: "agents",
        sort: "newest",
        source: "all",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
      />
  );

  await user.selectOptions(screen.getByRole("combobox", { name: "目录" }), "LLM");
  await user.click(screen.getByRole("button", { name: "收藏 示例仓库" }));

  expect(global.fetch).toHaveBeenCalledWith(
    "http://127.0.0.1:8000/api/bookmarks/gh-1?folder=LLM",
    expect.objectContaining({ method: "POST" })
  );
  expect(screen.getByRole("button", { name: "已收藏 示例仓库" })).toBeInTheDocument();
});

it("shows source health from the status endpoint", async () => {
  render(
    <FeedShell
      folders={[]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 2
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  expect(await screen.findByText("来源健康")).toBeInTheDocument();
  expect(
    await screen.findByText((_, node) => node?.textContent?.trim() === "1 / 2")
  ).toBeInTheDocument();
  expect(await screen.findByText("1 需要授权")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "今日摘要" })).toBeInTheDocument();
  expect(screen.queryByText("GitHub 热榜出现新的 agent 项目")).not.toBeInTheDocument();
  expect(screen.getByText("上次刷新")).toBeInTheDocument();
  expect(screen.getByText("最近运行")).toBeInTheDocument();
  expect(screen.getByText("scheduled")).toBeInTheDocument();
});

it("renders a dedicated digest page when the digest view is selected", async () => {
  render(
    <FeedShell
      folders={[]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 2
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        section: "all",
        view: "digest",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  expect(await screen.findByRole("heading", { name: "今日摘要" })).toBeInTheDocument();
  expect(await screen.findByText("今日详细解读")).toBeInTheDocument();
  expect(await screen.findByText("GitHub 方向今天集中在 agent 和工程化工具。")).toBeInTheDocument();
  expect(screen.queryByText("上次刷新")).not.toBeInTheDocument();
});

it("explains why X is empty when auth is missing", async () => {
  render(
    <FeedShell
      folders={[]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 2
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "x",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  expect(
    await screen.findByText("X / Twitter 需要先配置 X_BEARER_TOKEN 才能拉取实时内容。")
  ).toBeInTheDocument();
});

it("refreshes the feed from the top chrome", async () => {
  const user = userEvent.setup();
  let resolveRefresh!: (value: unknown) => void;
  const refreshPromise = new Promise((resolve) => {
    resolveRefresh = resolve;
  });

  global.fetch = vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input);
    if (url.endsWith("/api/sources/status")) {
      return {
        ok: true,
        json: async () => ({ sources: [] })
      } as Response;
    }
    if (url.endsWith("/api/feed/refresh")) {
      return refreshPromise as Promise<Response>;
    }
    throw new Error(`Unexpected fetch request: ${url}`);
  }) as typeof fetch;

  render(
    <FeedShell
      folders={[]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 0
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  await user.click(screen.getByRole("button", { name: "刷新" }));
  expect(screen.getByRole("button", { name: "刷新中" })).toBeDisabled();

  resolveRefresh({
    ok: true,
    json: async () => ({ ingested: 3, total_items: 9 })
  } as Response);

  expect(await screen.findByRole("button", { name: "刷新" })).toBeEnabled();
  expect(mockRefresh).toHaveBeenCalledTimes(1);
});

it("updates title and query when switching primary views, sections, and language", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 0
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  expect(screen.getByRole("heading", { name: "我的订阅" })).toBeInTheDocument();
  await user.click(screen.getByRole("link", { name: "热点" }));
  await user.click(screen.getByRole("button", { name: "热点精选" }));
  await user.click(screen.getByRole("button", { name: "English" }));

  expect(mockPush).toHaveBeenNthCalledWith(1, "/?view=trending&sort=popular");
  expect(mockPush).toHaveBeenNthCalledWith(2, "/?sort=popular&section=top-signals");
  expect(mockPush).toHaveBeenNthCalledWith(3, "/?lang=en");
});

it("navigates from sources and folders", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[{ id: "llm", name: "LLM", count: 2 }]}
      initialDigest={null}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 1,
        sources: 3
      }}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        section: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all",
        lang: "zh"
      }}
    />
  );

  await user.click(screen.getAllByRole("button", { name: "GitHub 热榜" })[0]);
  await user.click(screen.getByRole("button", { name: "收藏" }));
  await user.click(screen.getByRole("button", { name: "LLM" }));

  expect(mockPush).toHaveBeenNthCalledWith(1, "/?source=github");
  expect(mockPush).toHaveBeenNthCalledWith(2, "/?view=bookmarks&bookmarked=true");
  expect(mockPush).toHaveBeenNthCalledWith(3, "/?view=bookmarks&bookmarked=true&folder=LLM");
});
