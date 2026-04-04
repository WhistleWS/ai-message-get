import type {
  FeedItem,
  FeedItemRecord,
  FolderSummary,
  FeedQuery,
  FeedStats,
  FeedStatsRecord
} from "@/lib/types";

const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";

export function resolveApiBaseUrl(): string {
  if (typeof window === "undefined") {
    return process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
  }
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
}

function formatRelativeTime(isoDate: string): string {
  const now = Date.now();
  const target = new Date(isoDate).getTime();
  const diffMinutes = Math.round((target - now) / (1000 * 60));
  const absolute = Math.abs(diffMinutes);
  const formatter = new Intl.RelativeTimeFormat("en", { numeric: "auto" });

  if (absolute < 60) {
    return formatter.format(diffMinutes, "minute");
  }

  const diffHours = Math.round(diffMinutes / 60);
  if (Math.abs(diffHours) < 24) {
    return formatter.format(diffHours, "hour");
  }

  const diffDays = Math.round(diffHours / 24);
  return formatter.format(diffDays, "day");
}

export function mapBackendItem(item: FeedItemRecord): FeedItem {
  return {
    id: item.id,
    source: item.source === "hackernews" ? "Hacker News" : item.source.toUpperCase(),
    title: item.title,
    summary: item.summary,
    tags: [item.source, item.category],
    meta: item.score > 0 ? `${item.score} score` : item.category,
    timestamp: formatRelativeTime(item.published_at),
    publishedAt: item.published_at,
    url: item.url,
    bookmarked: false
  };
}

async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${resolveApiBaseUrl()}${path}`, {
    cache: "no-store"
  });
  if (!response.ok) {
    throw new Error(`Request failed for ${path}: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function fetchFeed(query: FeedQuery): Promise<FeedItem[]> {
  const params = new URLSearchParams();
  if (query.source && query.source !== "all") {
    params.set("source", query.source);
  }
  params.set("sort", query.sort ?? "newest");
  if (query.bookmarked) {
    params.set("bookmarked", "true");
  }
  if (query.folder) {
    params.set("folder", query.folder);
  }
  if (query.window && query.window !== "all") {
    params.set("window", query.window);
  }

  const route = query.q?.trim()
    ? `/api/search?q=${encodeURIComponent(query.q.trim())}&${params.toString()}`
    : `/api/feed?${params.toString()}`;
  const payload = await fetchJson<{ items: FeedItemRecord[] }>(route);
  return payload.items.map(mapBackendItem);
}

export async function fetchArchive(date: string): Promise<FeedItem[]> {
  const payload = await fetchJson<{ items: FeedItemRecord[] }>(
    `/api/archive?date=${encodeURIComponent(date)}`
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

export async function fetchFolders(): Promise<FolderSummary[]> {
  const payload = await fetchJson<{ folders: FolderSummary[] }>("/api/folders");
  return payload.folders;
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
