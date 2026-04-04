import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";

import FeedShell from "@/components/feed-shell";

const mockPush = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: mockPush })
}));

beforeEach(() => {
  mockPush.mockReset();
  global.fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({ item_id: "gh-1", folder: "Inbox", bookmarked: true })
  }) as typeof fetch;
});

it("switches ui and content language together", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[]}
      initialItems={[
        {
          id: "gh-1",
          source: "github",
          sourceLabel: { en: "GitHub", zh: "GitHub" },
          title: { en: "Example repo", zh: "示例仓库" },
          summary: { en: "A repo summary.", zh: "仓库摘要。" },
          tags: ["repo"],
          meta: { en: "1200 score", zh: "1200 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T09:00:00",
          url: "https://github.com/example/repo",
          bookmarked: false,
          section: "github",
          score: 1200
        }
      ]}
      initialStats={{ todayItems: 1, totalItems: 1, bookmarks: 0, sources: 1 }}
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
  expect(screen.getByText("示例仓库")).toBeInTheDocument();

  await user.click(screen.getByRole("button", { name: "English" }));

  expect(mockPush).toHaveBeenCalledWith("/?lang=en");
});
