import React from "react";
import { render, screen } from "@testing-library/react";
import { vi } from "vitest";

import FeedShell from "@/components/feed-shell";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() })
}));

it("renders the product shell", () => {
  render(
    <FeedShell
      folders={[]}
      initialItems={[]}
      initialQuery={{
        q: "",
        sort: "newest",
        source: "all",
        view: "feed",
        bookmarked: false,
        folder: "",
        window: "all"
      }}
      initialStats={{ todayItems: 0, totalItems: 0, bookmarks: 0, sources: 0 }}
    />
  );

  expect(screen.getByRole("heading", { name: "My Feed" })).toBeInTheDocument();
});
