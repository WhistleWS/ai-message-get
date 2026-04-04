import { getSectionCopy, getSourceLabel } from "@/lib/i18n";
import type {
  FeedItem,
  FeedItemRecord,
  FeedSection,
  FeedSectionKey,
  Locale,
  LocalizedText
} from "@/lib/types";

const SECTION_ORDER: FeedSectionKey[] = ["top-signals", "news", "papers", "github", "community"];
const SECTION_PRIORITY: Record<Exclude<FeedSectionKey, "top-signals">, number> = {
  news: 4,
  papers: 3,
  github: 2,
  community: 1
};
const OFFICIAL_SOURCES = new Set(["openai_blog", "anthropic_blog", "github", "arxiv", "huggingface_papers"]);
const STOPWORDS = new Set([
  "the",
  "and",
  "for",
  "with",
  "from",
  "that",
  "this",
  "into",
  "about",
  "using",
  "after",
  "over",
  "more",
  "than",
  "into",
  "launches",
  "launch",
  "update",
  "latest",
  "today",
  "what",
  "when",
  "your",
  "have",
  "just"
]);

type FeedCluster = {
  canonicalSection: Exclude<FeedSectionKey, "top-signals">;
  items: FeedItem[];
  key: string;
};

export function mapBackendItem(item: FeedItemRecord): FeedItem {
  const section = resolveSection(item);
  const sourceLabel = item.source_label_en || getSourceLabel(item.source, "en");
  const sourceLabelZh = item.source_label_zh || getSourceLabel(item.source, "zh");

  return {
    id: item.id,
    source: item.source,
    sourceLabel: { en: sourceLabel, zh: sourceLabelZh },
    title: { en: item.title, zh: item.title_zh || item.title },
    summary: { en: item.summary, zh: item.summary_zh || item.summary },
    meta: {
      en: item.score > 0 ? `${item.score} score` : item.category,
      zh: item.score > 0 ? `${item.score} 分` : item.category
    },
    timestamp: {
      en: formatRelativeTime(item.published_at, "en"),
      zh: formatRelativeTime(item.published_at, "zh")
    },
    tags: [item.source, item.category],
    publishedAt: item.published_at,
    url: item.url,
    bookmarked: item.bookmarked ?? false,
    section,
    score: item.score
  };
}

export function resolveSection(item: Pick<FeedItemRecord, "section" | "source" | "category">): FeedSectionKey {
  if (item.section) {
    return item.section;
  }
  if (item.source === "github") return "github";
  if (item.source === "arxiv" || item.source === "huggingface" || item.source === "huggingface_papers") return "papers";
  if (
    item.source === "hackernews" ||
    item.source === "reddit" ||
    item.source === "linuxdo" ||
    item.source === "linux_do" ||
    item.source === "x"
  ) {
    return "community";
  }
  if (
    item.source === "openai" ||
    item.source === "openai_blog" ||
    item.source === "anthropic" ||
    item.source === "anthropic_blog"
  ) {
    return "news";
  }
  return item.category === "news" ? "news" : "top-signals";
}

export function buildFeedSections(items: FeedItem[], locale: Locale): FeedSection[] {
  const clusters = clusterItems(items);
  const projected = clusters.map((cluster) => projectCluster(cluster));
  const topSignals = [...projected]
    .sort((left, right) => rankFeedItem(right) - rankFeedItem(left))
    .slice(0, 4);
  const spotlightIds = new Set(topSignals.map((item) => item.id));

  const grouped: Record<FeedSectionKey, FeedItem[]> = {
    "top-signals": topSignals,
    news: [],
    papers: [],
    github: [],
    community: []
  };

  for (const item of projected) {
    if (spotlightIds.has(item.id)) {
      continue;
    }
    grouped[item.section].push(item);
  }

  for (const key of SECTION_ORDER) {
    grouped[key].sort((left, right) => rankFeedItem(right) - rankFeedItem(left));
  }

  return SECTION_ORDER.map((key) => ({
    key,
    title: getSectionCopy(key, locale).title,
    description: getSectionCopy(key, locale).description,
    items: grouped[key]
  }));
}

function clusterItems(items: FeedItem[]): FeedCluster[] {
  const sorted = [...items].sort((left, right) => rankFeedItem(right) - rankFeedItem(left));
  const clusters: FeedCluster[] = [];

  for (const item of sorted) {
    const clusterKey = buildClusterKey(item);
    const existing = clusters.find((cluster) => shouldMergeIntoCluster(item, cluster, clusterKey));
    if (existing) {
      existing.items.push(item);
      existing.canonicalSection = pickCanonicalSection(existing.items);
      continue;
    }
    clusters.push({
      canonicalSection: pickCanonicalSection([item]),
      items: [item],
      key: clusterKey
    });
  }

  return clusters;
}

function projectCluster(cluster: FeedCluster): FeedItem {
  const lead = [...cluster.items].sort((left, right) => rankFeedItem(right) - rankFeedItem(left))[0];
  const relatedSources = uniqueByKey(
    cluster.items.map((item) => item.sourceLabel),
    (label) => `${label.en}|${label.zh}`
  );
  const tags = uniqueByKey(cluster.items.flatMap((item) => item.tags), (tag) => tag).slice(0, 5);
  const reasons = buildRankingReasons(cluster.items);
  const supportingCount = cluster.items.length;
  const supportingLinks = cluster.items
    .filter((item) => item.id !== lead.id)
    .slice(0, 4)
    .map((item) => ({
      label: item.sourceLabel,
      title: item.title,
      url: item.url
    }));

  return {
    ...lead,
    id: supportingCount > 1 ? `story-${cluster.key}` : lead.id,
    section: cluster.canonicalSection,
    score: cluster.items.reduce((sum, item) => sum + item.score, 0),
    supportingCount,
    relatedSources,
    rankingReasons: reasons,
    supportingLinks,
    tags
  };
}

function shouldMergeIntoCluster(item: FeedItem, cluster: FeedCluster, candidateKey: string): boolean {
  if (cluster.key === candidateKey) {
    return true;
  }
  return cluster.items.some((existing) => titlesLookRelated(existing.title.en, item.title.en));
}

function pickCanonicalSection(items: FeedItem[]): Exclude<FeedSectionKey, "top-signals"> {
  const sections = items.map((item) => item.section).filter((section): section is Exclude<FeedSectionKey, "top-signals"> => section !== "top-signals");
  if (sections.length === 0) {
    return "community";
  }
  return sections.sort((left, right) => SECTION_PRIORITY[right] - SECTION_PRIORITY[left])[0];
}

function buildRankingReasons(items: FeedItem[]): LocalizedText[] {
  const reasons: LocalizedText[] = [];
  const uniqueSources = new Set(items.map((item) => item.source));
  const topScore = Math.max(...items.map((item) => item.score));
  const newestTimestamp = Math.max(...items.map((item) => new Date(item.publishedAt).getTime()));

  if (uniqueSources.size >= 2) {
    reasons.push({ en: "Cross-source momentum", zh: "多源共振" });
  }
  if (items.some((item) => OFFICIAL_SOURCES.has(item.source))) {
    reasons.push({ en: "Official signal", zh: "官方信号" });
  }
  if (topScore >= 120) {
    reasons.push({ en: "High engagement", zh: "社区热度高" });
  }
  if (Date.now() - newestTimestamp <= 1000 * 60 * 60 * 24) {
    reasons.push({ en: "Breaking in 24h", zh: "24 小时内爆发" });
  }
  return reasons.slice(0, 3);
}

function buildClusterKey(item: FeedItem): string {
  const urlKey = item.url.replace(/^https?:\/\//, "").replace(/[?#].*$/, "").toLowerCase();
  const titleKey = normalizeTokenString(item.title.en);
  return urlKey || titleKey || item.id;
}

function titlesLookRelated(left: string, right: string): boolean {
  const leftTokens = tokenSet(left);
  const rightTokens = tokenSet(right);
  if (leftTokens.size === 0 || rightTokens.size === 0) {
    return false;
  }
  const overlap = [...leftTokens].filter((token) => rightTokens.has(token));
  const minSize = Math.min(leftTokens.size, rightTokens.size);
  return overlap.length >= 2 && overlap.length / minSize >= 0.5;
}

function tokenSet(value: string): Set<string> {
  return new Set(
    normalizeTokenString(value)
      .split(" ")
      .map((token) => token.trim())
      .filter(Boolean)
  );
}

function normalizeTokenString(value: string): string {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9\u4e00-\u9fa5\s]/g, " ")
    .split(/\s+/)
    .filter((token) => token.length >= 2 && !STOPWORDS.has(token))
    .join(" ");
}

function uniqueByKey<T>(items: T[], keyFn: (item: T) => string): T[] {
  const seen = new Set<string>();
  const unique: T[] = [];
  for (const item of items) {
    const key = keyFn(item);
    if (seen.has(key)) {
      continue;
    }
    seen.add(key);
    unique.push(item);
  }
  return unique;
}

function rankFeedItem(item: FeedItem): number {
  const freshness = new Date(item.publishedAt).getTime() / 100000000;
  return item.score * 10 + freshness + (item.supportingCount ?? 1) * 25;
}

function formatRelativeTime(isoDate: string, locale: Locale): string {
  const now = Date.now();
  const target = new Date(isoDate).getTime();
  const diffMinutes = Math.round((target - now) / (1000 * 60));
  const absolute = Math.abs(diffMinutes);
  const formatter = new Intl.RelativeTimeFormat(locale === "zh" ? "zh" : "en", { numeric: "auto" });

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
