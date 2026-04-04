import { mapBackendItem } from "@/lib/feed";
import type {
  DailyDigest,
  DailyDigestRecord,
  FeedItem,
  FeedItemRecord,
  FeedRefreshSummary,
  FeedQuery,
  RefreshRunRecord,
  RefreshStatus,
  FeedStats,
  FeedStatsRecord,
  FolderSummary,
  Locale,
  SourceStatusItem,
  SourceStatusRecord
} from "@/lib/types";

const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";

export function resolveApiBaseUrl(): string {
  if (typeof window === "undefined") {
    return process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
  }
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
}

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${resolveApiBaseUrl()}${path}`, {
    cache: "no-store",
    ...init
  });
  if (!response.ok) {
    throw new Error(`Request failed for ${path}: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

function appendQuery(params: URLSearchParams, key: string, value?: string | boolean) {
  if (typeof value === "boolean") {
    if (value) {
      params.set(key, "true");
    }
    return;
  }
  if (value) {
    params.set(key, value);
  }
}

function mapSourceFilterToApiValue(source?: FeedQuery["source"]): string | undefined {
  if (!source || source === "all") {
    return undefined;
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

export async function fetchFeed(query: FeedQuery): Promise<FeedItem[]> {
  const params = new URLSearchParams();
  appendQuery(params, "source", mapSourceFilterToApiValue(query.source));
  appendQuery(params, "section", query.section && query.section !== "all" ? query.section : undefined);
  appendQuery(params, "sort", query.sort ?? "newest");
  appendQuery(params, "bookmarked", query.bookmarked ?? false);
  appendQuery(params, "folder", query.folder);
  appendQuery(params, "window", query.window && query.window !== "all" ? query.window : undefined);
  appendQuery(params, "lang", query.lang ?? "zh");

  const suffix = params.toString();
  const route = query.q?.trim()
    ? `/api/search?q=${encodeURIComponent(query.q.trim())}${suffix ? `&${suffix}` : ""}`
    : `/api/feed${suffix ? `?${suffix}` : ""}`;
  const payload = await fetchJson<{ items: FeedItemRecord[] }>(route);
  return payload.items.map(mapBackendItem);
}

export async function fetchArchive(date: string, lang: Locale = "zh"): Promise<FeedItem[]> {
  const payload = await fetchJson<{ items: FeedItemRecord[] }>(
    `/api/archive?date=${encodeURIComponent(date)}&lang=${encodeURIComponent(lang)}`
  );
  return payload.items.map(mapBackendItem);
}

export async function fetchStats(): Promise<FeedStats> {
  const payload = await fetchJson<FeedStatsRecord>("/api/stats");
  return {
    todayItems: payload.today_items,
    totalItems: payload.total_items,
    bookmarks: payload.bookmarks,
    sources: payload.sources
  };
}

export async function fetchDailyDigest(lang: Locale = "zh"): Promise<DailyDigest | null> {
  const payload = await fetchJson<DailyDigestRecord | null>(`/api/digest/today?lang=${encodeURIComponent(lang)}`);
  if (!payload) {
    return null;
  }
  return {
    digestDate: payload.digest_date,
    title: payload.title,
    summary: payload.summary,
    detailSummary: payload.detail_summary,
    titleEn: payload.title_en,
    titleZh: payload.title_zh,
    summaryEn: payload.summary_en,
    summaryZh: payload.summary_zh,
    highlights: payload.highlights,
    highlightsEn: payload.highlights_en,
    highlightsZh: payload.highlights_zh,
    sources: payload.sources.map((source) => ({
      key: source.key,
      label: source.label,
      count: source.count
    })),
    sections: payload.sections.map((section) => ({
      key: section.key,
      title: section.title,
      summary: section.summary,
      count: section.count,
      items: section.items.map((item) => ({
        id: item.id,
        title: item.title,
        summary: item.summary,
        source: item.source,
        sourceLabel: item.source_label,
        url: item.url,
        publishedAt: item.published_at
      }))
    })),
    itemCount: payload.item_count,
    sourceCount: payload.source_count
  };
}

export async function fetchFolders(): Promise<FolderSummary[]> {
  const payload = await fetchJson<{ folders: FolderSummary[] }>("/api/folders");
  return payload.folders;
}

export async function refreshFeed(): Promise<FeedRefreshSummary> {
  const payload = await fetchJson<{ ingested: number; total_items: number }>("/api/feed/refresh", {
    method: "POST"
  });
  return {
    ingested: payload.ingested,
    totalItems: payload.total_items
  };
}

export async function fetchRefreshStatus(): Promise<RefreshStatus> {
  const payload = await fetchJson<{ last_refresh_at: string | null; runs: RefreshRunRecord[] }>("/api/feed/status");
  return {
    lastRefreshAt: payload.last_refresh_at,
    runs: payload.runs.map((run) => ({
      trigger: run.trigger,
      status: run.status,
      ingested: run.ingested,
      startedAt: run.started_at,
      finishedAt: run.finished_at,
      error: run.error ?? null
    }))
  };
}

export async function fetchSourceStatus(): Promise<SourceStatusItem[]> {
  const payload = await fetchJson<{ sources: SourceStatusRecord[] }>("/api/sources/status");
  return payload.sources.map((source) => ({
    source: source.source,
    section: source.section,
    sourceKind: source.source_kind,
    enabled: source.enabled,
    authRequired: source.auth_required,
    lastError: source.last_error ?? null
  }));
}

export async function bookmarkItem(itemId: string, folder = "Inbox"): Promise<void> {
  const response = await fetch(
    `${resolveApiBaseUrl()}/api/bookmarks/${encodeURIComponent(itemId)}?folder=${encodeURIComponent(folder)}`,
    {
      method: "POST"
    }
  );
  if (!response.ok) {
    throw new Error(`Bookmark request failed: ${response.status}`);
  }
}

export { mapBackendItem };
