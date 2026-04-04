import { describe, expect, it } from "vitest";

import { mapBackendItem } from "@/lib/api";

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
    expect(item.meta).toContain("1200");
    expect(item.tags).toContain("github");
    expect(item.tags).toContain("repository");
  });
});
