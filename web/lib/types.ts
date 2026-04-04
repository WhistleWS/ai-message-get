export type ViewMode = "grid" | "list";
export type SortMode = "newest" | "popular";
export type Locale = "zh" | "en";
export type ThemeName = "signal" | "ocean" | "forest" | "ember";
export type DigestSectionKey = "news" | "papers" | "github" | "community";
export type SourceFilter =
  | "all"
  | "github"
  | "arxiv"
  | "hackernews"
  | "reddit"
  | "linuxdo"
  | "openai"
  | "anthropic"
  | "huggingface"
  | "x";
export type FeedView = "feed" | "trending" | "recent" | "bookmarks" | "digest";
export type FeedSectionKey = "top-signals" | "news" | "papers" | "github" | "community";

export type LocalizedText = {
  en: string;
  zh: string;
};

export type FeedItem = {
  id: string;
  source: string;
  sourceLabel: LocalizedText;
  title: LocalizedText;
  summary: LocalizedText;
  meta: LocalizedText;
  timestamp: LocalizedText;
  tags: string[];
  publishedAt: string;
  url: string;
  bookmarked: boolean;
  section: FeedSectionKey;
  score: number;
  supportingCount?: number;
  relatedSources?: LocalizedText[];
  rankingReasons?: LocalizedText[];
  supportingLinks?: Array<{
    label: LocalizedText;
    title: LocalizedText;
    url: string;
  }>;
};

export type FeedItemRecord = {
  id: string;
  title: string;
  title_zh?: string;
  summary: string;
  summary_zh?: string;
  source: string;
  category: string;
  url: string;
  score: number;
  published_at: string;
  bookmarked?: boolean;
  section?: FeedSectionKey;
  source_label_en?: string;
  source_label_zh?: string;
};

export type FeedQuery = {
  q?: string;
  sort?: SortMode;
  source?: SourceFilter;
  section?: FeedSectionKey | "all";
  bookmarked?: boolean;
  folder?: string;
  window?: "all" | "recent";
  view?: FeedView;
  lang?: Locale;
};

export type FeedStats = {
  todayItems: number;
  totalItems: number;
  bookmarks: number;
  sources: number;
};

export type DailyDigest = {
  digestDate: string;
  title: string;
  summary: string;
  detailSummary: string;
  titleEn: string;
  titleZh: string;
  summaryEn: string;
  summaryZh: string;
  highlights: string[];
  highlightsEn: string[];
  highlightsZh: string[];
  sources: DailyDigestSource[];
  sections: DailyDigestSection[];
  itemCount: number;
  sourceCount: number;
};

export type DailyDigestSource = {
  key: string;
  label: string;
  count: number;
};

export type DailyDigestItem = {
  id: string;
  title: string;
  summary: string;
  source: string;
  sourceLabel: string;
  url: string;
  publishedAt: string;
};

export type DailyDigestSection = {
  key: DigestSectionKey;
  title: string;
  summary: string;
  count: number;
  items: DailyDigestItem[];
};

export type DailyDigestRecord = {
  digest_date: string;
  title: string;
  summary: string;
  detail_summary: string;
  title_en: string;
  title_zh: string;
  summary_en: string;
  summary_zh: string;
  highlights: string[];
  highlights_en: string[];
  highlights_zh: string[];
  sources: Array<{ key: string; label: string; count: number }>;
  sections: Array<{
    key: DigestSectionKey;
    title: string;
    summary: string;
    count: number;
    items: Array<{
      id: string;
      title: string;
      summary: string;
      source: string;
      source_label: string;
      url: string;
      published_at: string;
    }>;
  }>;
  item_count: number;
  source_count: number;
};

export type FeedStatsRecord = {
  today_items: number;
  total_items: number;
  bookmarks: number;
  sources: number;
};

export type FeedRefreshSummary = {
  ingested: number;
  totalItems: number;
};

export type RefreshRun = {
  trigger: string;
  status: string;
  ingested: number;
  startedAt: string;
  finishedAt: string;
  error: string | null;
};

export type RefreshRunRecord = {
  trigger: string;
  status: string;
  ingested: number;
  started_at: string;
  finished_at: string;
  error?: string | null;
};

export type RefreshStatus = {
  lastRefreshAt: string | null;
  runs: RefreshRun[];
};

export type SourceStatusItem = {
  source: string;
  section: string;
  sourceKind: string;
  enabled: boolean;
  authRequired: boolean;
  lastError: string | null;
};

export type SourceStatusRecord = {
  source: string;
  section: string;
  source_kind: string;
  enabled: boolean;
  auth_required: boolean;
  last_error?: string | null;
};

export type SourceHealthSummary = {
  total: number;
  enabled: number;
  authRequired: number;
  offline: number;
  errors: number;
};

export type FolderSummary = {
  id: string;
  name: string;
  count: number;
};

export type FeedSection = {
  key: FeedSectionKey;
  title: LocalizedText;
  description?: LocalizedText;
  items: FeedItem[];
};

export type FeedSurface = {
  items: FeedItem[];
  sections: FeedSection[];
};
