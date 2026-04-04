import React from "react";

import FeedShell from "@/components/feed-shell";
import { fetchDailyDigest, fetchFeed, fetchFolders, fetchStats } from "@/lib/api";
import { buildFeedSections } from "@/lib/feed";
import type { FeedQuery, FeedSectionKey, FeedView, Locale, SortMode, SourceFilter } from "@/lib/types";

type HomePageProps = {
  searchParams?: Promise<Record<string, string | string[] | undefined>>;
};

function normalizeQuery(params: Record<string, string | string[] | undefined>): Required<FeedQuery> {
  const q = typeof params.q === "string" ? params.q : "";
  const sort = params.sort === "popular" ? "popular" : "newest";
  const sourceValues: SourceFilter[] = [
    "all",
    "github",
    "arxiv",
    "hackernews",
    "reddit",
    "linuxdo",
    "openai",
    "anthropic",
    "huggingface",
    "x"
  ];
  const sourceParam = typeof params.source === "string" ? params.source : "all";
  const source = sourceValues.includes(sourceParam as SourceFilter)
    ? (sourceParam as SourceFilter)
    : "all";
  const viewValues: FeedView[] = ["feed", "trending", "recent", "bookmarks", "digest"];
  const viewParam = typeof params.view === "string" ? params.view : "feed";
  const view = viewValues.includes(viewParam as FeedView)
    ? (viewParam as FeedView)
    : "feed";
  const sectionValues: Array<FeedSectionKey | "all"> = [
    "all",
    "top-signals",
    "news",
    "papers",
    "github",
    "community"
  ];
  const sectionParam = typeof params.section === "string" ? params.section : "all";
  const section = sectionValues.includes(sectionParam as FeedSectionKey | "all")
    ? (sectionParam as FeedSectionKey | "all")
    : "all";
  const bookmarked = params.bookmarked === "true";
  const folder = typeof params.folder === "string" ? params.folder : "";
  const window = params.window === "recent" ? "recent" : "all";
  const langParam = typeof params.lang === "string" ? params.lang : "zh";
  const lang: Locale = langParam === "en" ? "en" : "zh";

  return { q, sort: sort as SortMode, source, view, bookmarked, folder, window, section, lang };
}

export default async function HomePage({ searchParams }: HomePageProps) {
  const resolvedParams = searchParams ? await searchParams : {};
  const query = normalizeQuery(resolvedParams);
  const [items, stats, folders, digest] = await Promise.all([
    query.view === "digest" ? Promise.resolve([]) : fetchFeed(query).catch(() => []),
    fetchStats().catch(() => ({
      todayItems: 0,
      totalItems: 0,
      bookmarks: 0,
      sources: 0
    })),
    fetchFolders().catch(() => []),
    fetchDailyDigest(query.lang).catch(() => null)
  ]);
  const sections = buildFeedSections(items, query.lang);

  return (
    <FeedShell
      folders={folders}
      initialDigest={digest}
      initialItems={items}
      initialQuery={query}
      initialStats={stats}
      sections={sections}
    />
  );
}
