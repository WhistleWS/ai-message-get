import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";

import FeedShell from "@/components/feed-shell";

const mockPush = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: mockPush }),
  useSearchParams: () => new URLSearchParams("q=agents&sort=newest")
}));

beforeEach(() => {
  mockPush.mockReset();
  global.fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({ item_id: "gh-1", folder: "Inbox", bookmarked: true })
  }) as typeof fetch;
});

it("saves a card through the bookmark API", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[]}
      initialItems={[
        {
          id: "gh-1",
          source: "GitHub",
          title: "example/repo",
          summary: "A useful GitHub repository.",
          tags: ["github", "repository"],
          meta: "1200 stars",
          timestamp: "today",
          publishedAt: "2026-04-02T09:00:00",
          url: "https://github.com/example/repo",
          bookmarked: false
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
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all"
      }}
    />
  );

  await user.click(screen.getByRole("button", { name: "Save example/repo" }));

  expect(global.fetch).toHaveBeenCalledWith(
    "http://127.0.0.1:8000/api/bookmarks/gh-1?folder=Inbox",
    expect.objectContaining({ method: "POST" })
  );
  expect(screen.getByRole("button", { name: "Saved example/repo" })).toBeInTheDocument();
});

it("updates title and query when switching primary views", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[]}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 0,
        sources: 0
      }}
      initialQuery={{ q: "", sort: "newest", source: "all", view: "feed" }}
    />
  );

  expect(screen.getByRole("heading", { name: "My Feed" })).toBeInTheDocument();
  await user.click(screen.getByRole("link", { name: "Trending" }));

  expect(mockPush).toHaveBeenCalledWith("/?view=trending&sort=popular");
});

it("navigates from sources and folders", async () => {
  const user = userEvent.setup();

  render(
    <FeedShell
      folders={[{ id: "llm", name: "LLM", count: 2 }]}
      initialItems={[]}
      initialStats={{
        todayItems: 0,
        totalItems: 0,
        bookmarks: 1,
        sources: 3
      }}
      initialQuery={{ q: "", sort: "newest", source: "all", view: "feed" }}
    />
  );

  await user.click(screen.getByRole("button", { name: "GitHub Trending" }));
  await user.click(screen.getByRole("button", { name: "Bookmarks" }));
  await user.click(screen.getByRole("button", { name: "LLM" }));

  expect(mockPush).toHaveBeenNthCalledWith(1, "/?source=github&sort=newest");
  expect(mockPush).toHaveBeenNthCalledWith(2, "/?view=bookmarks&sort=newest&bookmarked=true");
  expect(mockPush).toHaveBeenNthCalledWith(3, "/?view=bookmarks&sort=newest&bookmarked=true&folder=LLM");
});
