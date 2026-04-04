import React from "react";
import { render, screen } from "@testing-library/react";
import { vi } from "vitest";

import FeedShell from "@/components/feed-shell";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() })
}));

it("renders the bilingual product shell", () => {
  render(
    <FeedShell
      folders={[]}
      initialItems={[]}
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
      initialStats={{ todayItems: 0, totalItems: 0, bookmarks: 0, sources: 0 }}
    />
  );

  expect(screen.getByRole("heading", { name: "我的订阅" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "中文" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "今日摘要" })).toBeInTheDocument();
});
