export type ViewMode = "grid" | "list";
export type SortMode = "newest" | "popular";
export type SourceFilter = "all" | "github" | "arxiv" | "hackernews";
export type FeedView = "feed" | "trending" | "recent" | "bookmarks";

export type FeedItem = {
  id: string;
  source: string;
  title: string;
  summary: string;
  tags: string[];
  meta: string;
  timestamp: string;
  publishedAt: string;
  url: string;
  bookmarked: boolean;
};

export type FeedItemRecord = {
  id: string;
  title: string;
  summary: string;
  source: string;
  category: string;
  url: string;
  score: number;
  published_at: string;
};

export type FeedQuery = {
  q?: string;
  sort?: SortMode;
  source?: SourceFilter;
  bookmarked?: boolean;
  folder?: string;
  window?: "all" | "recent";
  view?: FeedView;
};

export type FeedStats = {
  todayItems: number;
  totalItems: number;
  bookmarks: number;
  sources: number;
};

export type FeedStatsRecord = {
  today_items: number;
  total_items: number;
  bookmarks: number;
  sources: number;
};

export type FolderSummary = {
  id: string;
  name: string;
  count: number;
};
