import React from "react";

import FeedShell from "@/components/feed-shell";
import { fetchFeed, fetchFolders, fetchStats } from "@/lib/api";
import type { FeedQuery, FeedView, SortMode, SourceFilter } from "@/lib/types";

type HomePageProps = {
  searchParams?: Promise<Record<string, string | string[] | undefined>>;
};

function normalizeQuery(params: Record<string, string | string[] | undefined>): Required<FeedQuery> {
  const q = typeof params.q === "string" ? params.q : "";
  const sort = params.sort === "popular" ? "popular" : "newest";
  const sourceValues: SourceFilter[] = ["all", "github", "arxiv", "hackernews"];
  const sourceParam = typeof params.source === "string" ? params.source : "all";
  const source = sourceValues.includes(sourceParam as SourceFilter)
    ? (sourceParam as SourceFilter)
    : "all";
  const viewValues: FeedView[] = ["feed", "trending", "recent", "bookmarks"];
  const viewParam = typeof params.view === "string" ? params.view : "feed";
  const view = viewValues.includes(viewParam as FeedView)
    ? (viewParam as FeedView)
    : "feed";
  const bookmarked = params.bookmarked === "true";
  const folder = typeof params.folder === "string" ? params.folder : "";
  const window = params.window === "recent" ? "recent" : "all";

  return { q, sort: sort as SortMode, source, view, bookmarked, folder, window };
}

export default async function HomePage({ searchParams }: HomePageProps) {
  const resolvedParams = searchParams ? await searchParams : {};
  const query = normalizeQuery(resolvedParams);
  const [items, stats, folders] = await Promise.all([
    fetchFeed(query).catch(() => []),
    fetchStats().catch(() => ({
      todayItems: 0,
      totalItems: 0,
      bookmarks: 0,
      sources: 0
    })),
    fetchFolders().catch(() => [])
  ]);

  return <FeedShell folders={folders} initialItems={items} initialQuery={query} initialStats={stats} />;
}
