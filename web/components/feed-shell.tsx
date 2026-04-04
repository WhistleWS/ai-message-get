"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { bookmarkItem, fetchDailyDigest, fetchRefreshStatus, fetchSourceStatus, refreshFeed } from "@/lib/api";
import { buildFeedSections } from "@/lib/feed";
import { getSourceLabel, getUiCopy, getViewTitle, localizeText } from "@/lib/i18n";
import { DEFAULT_THEME, readStoredTheme, writeStoredTheme } from "@/lib/themes";
import type {
  DailyDigest,
  FeedItem,
  FeedQuery,
  FeedSection,
  FeedSectionKey,
  FeedStats,
  FeedView,
  FolderSummary,
  Locale,
  RefreshStatus,
  SourceHealthSummary,
  SourceStatusItem,
  SourceFilter,
  ThemeName,
  ViewMode
} from "@/lib/types";

import ContentCard from "@/components/content-card";
import DailyDigestPage from "@/components/daily-digest-page";
import FilterBar from "@/components/filter-bar";
import Header from "@/components/header";
import RefreshLogPanel from "@/components/refresh-log-panel";
import Sidebar from "@/components/sidebar";
import StatsPanel from "@/components/stats-panel";

type FeedShellProps = {
  folders: FolderSummary[];
  initialDigest?: DailyDigest | null;
  initialItems: FeedItem[];
  initialStats: FeedStats;
  initialQuery: Required<FeedQuery>;
  sections?: FeedSection[];
};

type BookmarkFolderOption = {
  label: string;
  value: string;
};

const EMPTY_SOURCE_HEALTH: SourceHealthSummary = {
  total: 0,
  enabled: 0,
  authRequired: 0,
  offline: 0,
  errors: 0
};

const EMPTY_REFRESH_STATUS: RefreshStatus = {
  lastRefreshAt: null,
  runs: []
};

function resolveBookmarkFolder(initialFolder: string, folders: FolderSummary[]): string {
  return initialFolder || "Inbox";
}

function buildBookmarkFolderOptions(
  folders: FolderSummary[],
  locale: Locale,
  selectedFolder: string
): BookmarkFolderOption[] {
  const ui = getUiCopy(locale);
  const options: BookmarkFolderOption[] = [{ label: ui.inbox, value: "Inbox" }];

  for (const folder of folders) {
    if (!options.some((option) => option.value === folder.name)) {
      options.push({ label: folder.name, value: folder.name });
    }
  }

  if (selectedFolder && !options.some((option) => option.value === selectedFolder)) {
    options.push({ label: selectedFolder, value: selectedFolder });
  }

  return options;
}

function summarizeSourceHealth(sources: SourceStatusItem[]): SourceHealthSummary {
  const enabled = sources.filter((source) => source.enabled).length;
  const authRequired = sources.filter((source) => source.authRequired).length;
  const errors = sources.filter((source) => Boolean(source.lastError)).length;

  return {
    total: sources.length,
    enabled,
    authRequired,
    offline: sources.length - enabled,
    errors
  };
}

function mapSourceFilterToStatusKey(source: SourceFilter): string | null {
  if (source === "all") {
    return null;
  }
  if (source === "openai") {
    return "openai_blog";
  }
  if (source === "anthropic") {
    return "anthropic_blog";
  }
  if (source === "huggingface") {
    return "huggingface_papers";
  }
  if (source === "linuxdo") {
    return "linux_do";
  }
  return source;
}

function getEmptyStateHint(
  source: SourceFilter,
  statuses: SourceStatusItem[],
  locale: Locale,
  defaultHint: string
): string {
  const statusKey = mapSourceFilterToStatusKey(source);
  if (!statusKey) {
    return defaultHint;
  }

  const sourceStatus = statuses.find((item) => item.source === statusKey);
  if (!sourceStatus) {
    return defaultHint;
  }

  const label = getSourceLabel(source, locale);
  if (!sourceStatus.enabled && sourceStatus.authRequired && statusKey === "x") {
    return locale === "zh"
      ? `${label} 需要先配置 X_BEARER_TOKEN 才能拉取实时内容。`
      : `${label} needs X_BEARER_TOKEN before it can fetch live content.`;
  }
  if (sourceStatus.lastError) {
    return locale === "zh"
      ? `${label} 当前抓取失败，请查看来源健康状态或稍后重试。`
      : `${label} is currently failing to fetch. Check source health or retry later.`;
  }
  if (!sourceStatus.enabled) {
    return locale === "zh"
      ? `${label} 当前未启用，请检查来源配置。`
      : `${label} is not enabled right now. Check the source configuration.`;
  }
  return defaultHint;
}

function formatRefreshTimestamp(value: string | null, locale: Locale): string {
  if (!value) {
    return "—";
  }
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat(locale === "zh" ? "zh-CN" : "en-US", {
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  }).format(parsed);
}

function buildSearchUrl(query: Required<FeedQuery>): string {
  const params = new URLSearchParams();

  if (query.q) {
    params.set("q", query.q);
  }
  if (query.view !== "feed") {
    params.set("view", query.view);
  }
  if (query.source !== "all") {
    params.set("source", query.source);
  }
  if (query.sort !== "newest") {
    params.set("sort", query.sort);
  }
  if (query.bookmarked) {
    params.set("bookmarked", "true");
  }
  if (query.folder) {
    params.set("folder", query.folder);
  }
  if (query.window !== "all") {
    params.set("window", query.window);
  }
  if (query.section && query.section !== "all") {
    params.set("section", query.section);
  }
  if (query.lang === "en") {
    params.set("lang", query.lang);
  }

  const search = params.toString();
  return search ? `/?${search}` : "/";
}

function resolveQuery(next: Partial<Required<FeedQuery>>, current: Required<FeedQuery>): Required<FeedQuery> {
  return {
    q: next.q ?? current.q,
    sort: next.sort ?? current.sort,
    source: next.source ?? current.source,
    section: next.section ?? current.section,
    bookmarked: next.bookmarked ?? current.bookmarked,
    folder: next.folder ?? current.folder,
    window: next.window ?? current.window,
    view: next.view ?? current.view,
    lang: next.lang ?? current.lang
  };
}

export default function FeedShell({
  folders,
  initialDigest = null,
  initialItems,
  initialStats,
  initialQuery,
  sections
}: FeedShellProps) {
  const router = useRouter();
  const [viewMode, setViewMode] = useState<ViewMode>("grid");
  const [refreshing, setRefreshing] = useState(false);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [theme, setTheme] = useState<ThemeName>(DEFAULT_THEME);
  const [refreshStatus, setRefreshStatus] = useState<RefreshStatus>(EMPTY_REFRESH_STATUS);
  const [sourceHealth, setSourceHealth] = useState<SourceHealthSummary>(EMPTY_SOURCE_HEALTH);
  const [sourceStatuses, setSourceStatuses] = useState<SourceStatusItem[]>([]);
  const [dailyDigest, setDailyDigest] = useState<DailyDigest | null>(initialDigest);
  const [bookmarkFolder, setBookmarkFolder] = useState<string>(() =>
    resolveBookmarkFolder(initialQuery.folder, folders)
  );
  const [savedIds, setSavedIds] = useState<Set<string>>(
    new Set(initialItems.filter((item) => item.bookmarked).map((item) => item.id))
  );

  const locale: Locale = initialQuery.lang ?? "zh";
  const ui = getUiCopy(locale);
  const title = getViewTitle(initialQuery, locale);
  const archiveDate = initialItems[0]?.publishedAt?.slice(0, 10) ?? new Date().toISOString().slice(0, 10);
  const activeSection: FeedSectionKey | "all" = initialQuery.section && initialQuery.section !== "all"
    ? initialQuery.section
    : "all";
  const allSections = sections && sections.length > 0 ? sections : buildFeedSections(initialItems, locale);
  const visibleSections =
    activeSection === "all"
      ? allSections
      : allSections.filter((section) => section.key === activeSection);
  const renderedSections = visibleSections.filter((section) => section.items.length > 0);
  const isDigestView = initialQuery.view === "digest";

  useEffect(() => {
    document.documentElement.lang = locale === "zh" ? "zh-Hans" : "en";
    document.title = `${ui.appName} · ${title}`;
  }, [locale, title, ui.appName]);

  useEffect(() => {
    const savedTheme = readStoredTheme();
    if (savedTheme) {
      setTheme(savedTheme);
    }
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    writeStoredTheme(theme);
  }, [theme]);

  useEffect(() => {
    setSavedIds(new Set(initialItems.filter((item) => item.bookmarked).map((item) => item.id)));
  }, [initialItems]);

  useEffect(() => {
    setDailyDigest(initialDigest);
  }, [initialDigest]);

  useEffect(() => {
    setBookmarkFolder(resolveBookmarkFolder(initialQuery.folder, folders));
  }, [folders, initialQuery.folder]);

  useEffect(() => {
    let cancelled = false;

    async function loadRuntimeStatus() {
      try {
        const [sources, status, digest] = await Promise.all([
          fetchSourceStatus(),
          fetchRefreshStatus(),
          fetchDailyDigest(locale).catch(() => null)
        ]);
        if (!cancelled) {
          setSourceStatuses(sources);
          setSourceHealth(summarizeSourceHealth(sources));
          setRefreshStatus(status);
          setDailyDigest(digest);
        }
      } catch {
        if (!cancelled) {
          setSourceStatuses([]);
          setSourceHealth(EMPTY_SOURCE_HEALTH);
          setRefreshStatus(EMPTY_REFRESH_STATUS);
          setDailyDigest(null);
        }
      }
    }

    void loadRuntimeStatus();

    return () => {
      cancelled = true;
    };
  }, []);

  function pushQuery(next: Partial<Required<FeedQuery>>) {
    const nextQuery = resolveQuery(next, initialQuery);
    router.push(buildSearchUrl(nextQuery));
  }

  function handleSelectView(view: FeedView) {
    if (view === "trending") {
      pushQuery({
        view,
        sort: "popular",
        source: "all",
        section: "all",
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
        section: "all",
        bookmarked: false,
        folder: "",
        window: "recent"
      });
      return;
    }

    if (view === "digest") {
      pushQuery({
        view,
        sort: "newest",
        source: "all",
        section: "all",
        bookmarked: false,
        folder: "",
        window: "all"
      });
      return;
    }

    pushQuery({
      view,
      sort: "newest",
      source: "all",
      section: "all",
      bookmarked: false,
      folder: "",
      window: "all"
    });
  }

  function handleSelectSource(source: SourceFilter) {
    pushQuery({
      view: "feed",
      source,
      section: "all",
      sort: "newest",
      bookmarked: false,
      folder: "",
      window: "all"
    });
  }

  function handleSelectSection(section: FeedSectionKey | "all") {
    pushQuery({
      view: "feed",
      source: "all",
      section,
      sort: section === "top-signals" ? "popular" : initialQuery.sort,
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
      section: "all",
      bookmarked: true,
      folder: folder ?? "",
      window: "all"
    });
  }

  function handleChangeLocale(nextLocale: Locale) {
    pushQuery({ lang: nextLocale });
  }

  async function handleRefresh() {
    if (refreshing) {
      return;
    }

    setRefreshing(true);
    try {
      await refreshFeed();
      const [sources, status, digest] = await Promise.all([
        fetchSourceStatus().catch(() => []),
        fetchRefreshStatus().catch(() => EMPTY_REFRESH_STATUS),
        fetchDailyDigest(locale).catch(() => null)
      ]);
      setSourceStatuses(sources);
      setSourceHealth(summarizeSourceHealth(sources));
      setRefreshStatus(status);
      setDailyDigest(digest);
      router.refresh();
    } finally {
      setRefreshing(false);
    }
  }

  async function handleSave(itemId: string, folder: string) {
    setSavingId(itemId);
    try {
      await bookmarkItem(itemId, folder);
      setSavedIds((current) => new Set(current).add(itemId));
    } finally {
      setSavingId(null);
    }
  }

  return (
    <main className="shell">
      <Sidebar
        activeFolder={initialQuery.folder}
        activeSection={activeSection}
        activeSource={initialQuery.source}
        activeView={initialQuery.view}
        folders={folders}
        locale={locale}
        onSelectBookmarks={handleSelectBookmarks}
        onSelectSection={handleSelectSection}
        onSelectSource={handleSelectSource}
        onSelectView={handleSelectView}
      />

      <section className="content">
        <Header
          copy={ui}
          defaultQuery={initialQuery.q}
          title={title}
          onSearch={(query) => pushQuery({ q: query })}
        />
        <FilterBar
          activeSource={initialQuery.source}
          activeSort={initialQuery.sort}
          activeTheme={theme}
          locale={locale}
          onChangeLocale={handleChangeLocale}
          onChangeSource={(source) => handleSelectSource(source)}
          onChangeSort={(sort) =>
            pushQuery({
              sort,
              view: initialQuery.view === "recent" && sort === "popular" ? "feed" : initialQuery.view
            })
          }
          onChangeTheme={setTheme}
          onChangeView={setViewMode}
          showFeedControls={!isDigestView}
          viewMode={viewMode}
        />

        {!isDigestView ? (
          <>
            <section className="content-meta">
              <StatsPanel
                lastRefreshText={formatRefreshTimestamp(refreshStatus.lastRefreshAt, locale)}
                locale={locale}
                sourceHealth={sourceHealth}
                stats={initialStats}
              />
              <RefreshLogPanel
                formatTimestamp={(value) => formatRefreshTimestamp(value, locale)}
                locale={locale}
                runs={refreshStatus.runs}
              />
              <div className="content-meta-actions">
                <button
                  className={`refresh-button${refreshing ? " loading" : ""}`}
                  disabled={refreshing}
                  onClick={handleRefresh}
                  type="button"
                >
                  {refreshing ? ui.refreshing : ui.refresh}
                </button>
                <a className="archive-link" href={`/archive/${archiveDate}${locale === "en" ? "?lang=en" : ""}`}>
                  {ui.archiveSnapshot}
                </a>
              </div>
            </section>

            <div className="section-stack">
              {renderedSections.length > 0 ? (
                renderedSections.map((section, sectionIndex) => (
                  <section
                    className={`feed-section${section.key === "top-signals" ? " featured-section" : ""}`}
                    id={`section-${section.key}`}
                    key={section.key}
                    style={{ animationDelay: `${0.1 + sectionIndex * 0.05}s` }}
                  >
                    <div className="section-header">
                      <div>
                        <p className="panel-title">{localizeText(section.title, locale)}</p>
                        {section.description ? (
                          <p className="section-description">
                            {localizeText(section.description, locale)}
                          </p>
                        ) : null}
                      </div>
                      <span className="section-count">{section.items.length}</span>
                    </div>

                    <div className={viewMode === "grid" ? "card-grid" : "card-list"}>
                      {section.items.map((item, index) => (
                        <div key={item.id} style={{ animationDelay: `${0.15 + index * 0.06}s` }}>
                          <ContentCard
                            bookmarkFolder={bookmarkFolder}
                            bookmarkFolderOptions={buildBookmarkFolderOptions(folders, locale, bookmarkFolder)}
                            bookmarked={savedIds.has(item.id)}
                            isSaving={savingId === item.id}
                            item={item}
                            locale={locale}
                            onBookmarkFolderChange={setBookmarkFolder}
                            onSave={() => handleSave(item.id, bookmarkFolder)}
                            variant={section.key === "top-signals" ? "featured" : "default"}
                          />
                        </div>
                      ))}
                    </div>
                  </section>
                ))
              ) : (
                <section className="empty-state">
                  <p className="panel-title">{ui.noItems}</p>
                  <p>{getEmptyStateHint(initialQuery.source, sourceStatuses, locale, ui.emptyHint)}</p>
                </section>
              )}
            </div>
          </>
        ) : (
          <DailyDigestPage
            bookmarkedIds={savedIds}
            digest={dailyDigest}
            locale={locale}
            onBookmark={(itemId) => void handleSave(itemId, "Inbox")}
            savingId={savingId}
          />
        )}
      </section>
    </main>
  );
}
