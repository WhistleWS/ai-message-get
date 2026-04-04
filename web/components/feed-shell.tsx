"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";

import { bookmarkItem } from "@/lib/api";
import type { FeedItem, FeedQuery, FeedStats, FeedView, FolderSummary, SourceFilter, ViewMode } from "@/lib/types";

import ContentCard from "@/components/content-card";
import FilterBar from "@/components/filter-bar";
import Header from "@/components/header";
import Sidebar from "@/components/sidebar";
import StatsPanel from "@/components/stats-panel";

type FeedShellProps = {
  folders: FolderSummary[];
  initialItems: FeedItem[];
  initialStats: FeedStats;
  initialQuery: Required<FeedQuery>;
};

export default function FeedShell({
  folders,
  initialItems,
  initialStats,
  initialQuery
}: FeedShellProps) {
  const router = useRouter();
  const [viewMode, setViewMode] = useState<ViewMode>("grid");
  const [savingId, setSavingId] = useState<string | null>(null);
  const [savedIds, setSavedIds] = useState<Set<string>>(
    new Set(initialItems.filter((item) => item.bookmarked).map((item) => item.id))
  );

  const latestArchiveDate = initialItems[0]?.publishedAt?.slice(0, 10) ?? new Date().toISOString().slice(0, 10);

  function pushQuery(next: Partial<Required<FeedQuery>>) {
    const query = new URLSearchParams();
    const source = next.source ?? initialQuery.source;
    const sort = next.sort ?? initialQuery.sort;
    const q = next.q ?? initialQuery.q;
    const view = next.view ?? initialQuery.view;
    const bookmarked = next.bookmarked ?? initialQuery.bookmarked;
    const folder = next.folder ?? initialQuery.folder;
    const window = next.window ?? initialQuery.window;

    if (q) {
      query.set("q", q);
    }
    if (view && view !== "feed") {
      query.set("view", view);
    }
    if (source && source !== "all") {
      query.set("source", source);
    }
    if (sort) {
      query.set("sort", sort);
    }
    if (bookmarked) {
      query.set("bookmarked", "true");
    }
    if (folder) {
      query.set("folder", folder);
    }
    if (window && window !== "all") {
      query.set("window", window);
    }
    const search = query.toString();
    router.push(search ? `/?${search}` : "/");
  }

  function getTitle(): string {
    if (initialQuery.folder) {
      return initialQuery.folder;
    }
    if (initialQuery.view === "bookmarks") {
      return "Bookmarks";
    }
    if (initialQuery.view === "trending") {
      return "Trending";
    }
    if (initialQuery.view === "recent") {
      return "Recent";
    }
    if (initialQuery.source === "github") {
      return "GitHub Trending";
    }
    if (initialQuery.source === "arxiv") {
      return "ArXiv Papers";
    }
    if (initialQuery.source === "hackernews") {
      return "Hacker News";
    }
    return "My Feed";
  }

  function handleSelectView(view: FeedView) {
    if (view === "trending") {
      pushQuery({
        view,
        sort: "popular",
        source: "all",
        bookmarked: false,
        folder: "",
        window: "all"
      });
      return;
    }
    if (view === "recent") {
      pushQuery({
        view,
        sort: "newest",
        source: "all",
        bookmarked: false,
        folder: "",
        window: "recent"
      });
      return;
    }
    pushQuery({
      view,
      sort: "newest",
      source: "all",
      bookmarked: false,
      folder: "",
      window: "all"
    });
  }

  function handleSelectSource(source: SourceFilter) {
    pushQuery({
      view: "feed",
      source,
      sort: "newest",
      bookmarked: false,
      folder: "",
      window: "all"
    });
  }

  function handleSelectBookmarks(folder?: string) {
    pushQuery({
      view: "bookmarks",
      sort: "newest",
      source: "all",
      bookmarked: true,
      folder: folder ?? "",
      window: "all"
    });
  }

  async function handleSave(itemId: string) {
    setSavingId(itemId);
    try {
      await bookmarkItem(itemId);
      setSavedIds((current) => new Set(current).add(itemId));
    } finally {
      setSavingId(null);
    }
  }

  return (
    <main className="shell">
      <Sidebar
        activeFolder={initialQuery.folder}
        activeSource={initialQuery.source}
        activeView={initialQuery.view}
        folders={folders}
        onSelectBookmarks={handleSelectBookmarks}
        onSelectSource={handleSelectSource}
        onSelectView={handleSelectView}
      />

      <section className="content">
        <Header
          defaultQuery={initialQuery.q}
          title={getTitle()}
          onSearch={(query) => pushQuery({ q: query })}
        />
        <FilterBar
          activeSort={initialQuery.sort}
          activeSource={initialQuery.source}
          onChangeSource={(source) => pushQuery({ source })}
          onChangeSort={(sort) => pushQuery({ sort })}
          onChangeView={setViewMode}
          viewMode={viewMode}
        />

        <section className="content-meta">
          <StatsPanel stats={initialStats} />
          <a className="archive-link" href={`/archive/${latestArchiveDate}`}>
            Open archive snapshot
          </a>
        </section>

        <div className={viewMode === "grid" ? "card-grid" : "card-list"}>
          {initialItems.map((item, index) => (
            <div key={item.id} style={{ animationDelay: `${0.15 + index * 0.07}s` }}>
              <ContentCard
                bookmarked={savedIds.has(item.id)}
                isSaving={savingId === item.id}
                meta={item.meta}
                onSave={() => handleSave(item.id)}
                source={item.source}
                summary={item.summary}
                tags={item.tags}
                timestamp={item.timestamp}
                title={item.title}
                url={item.url}
              />
            </div>
          ))}
        </div>

        {initialItems.length === 0 ? (
          <section className="empty-state">
            <p className="panel-title">No items yet</p>
            <p>Run a refresh or broaden the filters to pull more live sources.</p>
          </section>
        ) : null}
      </section>
    </main>
  );
}
