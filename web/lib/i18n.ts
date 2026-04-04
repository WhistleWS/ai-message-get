import type { FeedSectionKey, Locale, LocalizedText, FeedQuery } from "@/lib/types";

export type UiCopy = {
  appName: string;
  subtitle: string;
  myFeed: string;
  trending: string;
  recent: string;
  digest: string;
  bookmarks: string;
  sources: string;
  mySpace: string;
  sections: string;
  allSources: string;
  allSections: string;
  newest: string;
  popular: string;
  grid: string;
  list: string;
  searchPlaceholder: string;
  archiveSnapshot: string;
  noItems: string;
  emptyHint: string;
  bookmark: string;
  bookmarked: string;
  saving: string;
  refresh: string;
  refreshing: string;
  sourceHealth: string;
  authRequired: string;
  allLive: string;
  lastRefresh: string;
  recentRuns: string;
  noRuns: string;
  refreshSuccess: string;
  refreshFailed: string;
  languageLabel: string;
  folder: string;
  inbox: string;
  zh: string;
  en: string;
  todayCoverage: string;
  sourceCount: string;
  bookmarkCount: string;
  whyItMatters: string;
  signalCount: string;
  sourceCoverage: string;
  dailyDigest: string;
  themeLabel: string;
  digestDetailHeading: string;
  digestTopSources: string;
  digestHighlights: string;
  digestSectionItems: string;
  digestEmpty: string;
};

const UI_COPY: Record<Locale, UiCopy> = {
  zh: {
    appName: "PULSE AI",
    subtitle: "混合型 AI 热点信息雷达",
    myFeed: "我的订阅",
    trending: "热点",
    recent: "最近",
    digest: "今日摘要",
    bookmarks: "收藏",
    sources: "来源",
    mySpace: "我的空间",
    sections: "分区",
    allSources: "全部来源",
    allSections: "全部分区",
    newest: "最新",
    popular: "最热",
    grid: "网格",
    list: "列表",
    searchPlaceholder: "搜索主题、论文或仓库...",
    archiveSnapshot: "打开归档快照",
    noItems: "暂无内容",
    emptyHint: "刷新一下或放宽筛选，看看更广的热点信号。",
    bookmark: "收藏",
    bookmarked: "已收藏",
    saving: "收藏中",
    refresh: "刷新",
    refreshing: "刷新中",
    sourceHealth: "来源健康",
    authRequired: "需要授权",
    allLive: "全部在线",
    lastRefresh: "上次刷新",
    recentRuns: "最近运行",
    noRuns: "还没有运行记录",
    refreshSuccess: "成功",
    refreshFailed: "失败",
    languageLabel: "语言",
    folder: "目录",
    inbox: "收件箱",
    zh: "中文",
    en: "English",
    todayCoverage: "今日 / 总量",
    sourceCount: "来源数",
    bookmarkCount: "收藏数",
    whyItMatters: "上榜原因",
    signalCount: "条信号",
    sourceCoverage: "来源覆盖",
    dailyDigest: "今日摘要",
    themeLabel: "主题",
    digestDetailHeading: "今日详细解读",
    digestTopSources: "重点来源",
    digestHighlights: "核心看点",
    digestSectionItems: "今日条目",
    digestEmpty: "今天还没有生成摘要，先执行一次拉新。"
  },
  en: {
    appName: "PULSE AI",
    subtitle: "Local-first intelligence board",
    myFeed: "My Feed",
    trending: "Trending",
    recent: "Recent",
    digest: "Digest",
    bookmarks: "Bookmarks",
    sources: "Sources",
    mySpace: "My Space",
    sections: "Sections",
    allSources: "All Sources",
    allSections: "All Sections",
    newest: "Newest",
    popular: "Popular",
    grid: "Grid",
    list: "List",
    searchPlaceholder: "Search topics, papers, or repos...",
    archiveSnapshot: "Open archive snapshot",
    noItems: "No items yet",
    emptyHint: "Run a refresh or broaden the filters to pull more live sources.",
    bookmark: "Bookmark",
    bookmarked: "Bookmarked",
    saving: "Saving",
    refresh: "Refresh",
    refreshing: "Refreshing",
    sourceHealth: "Source health",
    authRequired: "auth required",
    allLive: "all live",
    lastRefresh: "Last refresh",
    recentRuns: "Recent runs",
    noRuns: "No runs yet",
    refreshSuccess: "Success",
    refreshFailed: "Failed",
    languageLabel: "Language",
    folder: "Folder",
    inbox: "Inbox",
    zh: "中文",
    en: "English",
    todayCoverage: "Today / Total",
    sourceCount: "Sources",
    bookmarkCount: "Bookmarks",
    whyItMatters: "Why it matters",
    signalCount: "signals",
    sourceCoverage: "Coverage",
    dailyDigest: "Daily digest",
    themeLabel: "Theme",
    digestDetailHeading: "Today's detailed readout",
    digestTopSources: "Top sources",
    digestHighlights: "Key takeaways",
    digestSectionItems: "Today's items",
    digestEmpty: "No digest has been generated yet. Run a refresh first."
  }
};

const SECTION_COPY: Record<
  FeedSectionKey,
  Record<Locale, { title: LocalizedText; description: LocalizedText }>
> = {
  "top-signals": {
    zh: {
      title: { en: "Top Signals", zh: "热点精选" },
      description: {
        en: "High-signal items ranked by freshness, relevance, and cross-source traction.",
        zh: "按新鲜度、相关性和跨源热度筛出的高信号内容。"
      }
    },
    en: {
      title: { en: "Top Signals", zh: "热点精选" },
      description: {
        en: "High-signal items ranked by freshness, relevance, and cross-source traction.",
        zh: "按新鲜度、相关性和跨源热度筛出的高信号内容。"
      }
    }
  },
  news: {
    zh: {
      title: { en: "News", zh: "资讯" },
      description: {
        en: "Official announcements, release notes, and fast-moving updates.",
        zh: "官方公告、版本发布和快速更新。"
      }
    },
    en: {
      title: { en: "News", zh: "资讯" },
      description: {
        en: "Official announcements, release notes, and fast-moving updates.",
        zh: "官方公告、版本发布和快速更新。"
      }
    }
  },
  papers: {
    zh: {
      title: { en: "Papers", zh: "论文" },
      description: {
        en: "Research, benchmarks, and technical write-ups worth reading closely.",
        zh: "值得精读的研究、基准测试和技术文章。"
      }
    },
    en: {
      title: { en: "Papers", zh: "论文" },
      description: {
        en: "Research, benchmarks, and technical write-ups worth reading closely.",
        zh: "值得精读的研究、基准测试和技术文章。"
      }
    }
  },
  github: {
    zh: {
      title: { en: "GitHub", zh: "GitHub" },
      description: {
        en: "Repositories, launches, and implementation breadcrumbs from builders.",
        zh: "来自开发者的仓库、发布和实现线索。"
      }
    },
    en: {
      title: { en: "GitHub", zh: "GitHub" },
      description: {
        en: "Repositories, launches, and implementation breadcrumbs from builders.",
        zh: "来自开发者的仓库、发布和实现线索。"
      }
    }
  },
  community: {
    zh: {
      title: { en: "Community", zh: "社区" },
      description: {
        en: "Discussions, reactions, and social signal from the AI community.",
        zh: "AI 社区里的讨论、反馈和社交信号。"
      }
    },
    en: {
      title: { en: "Community", zh: "社区" },
      description: {
        en: "Discussions, reactions, and social signal from the AI community.",
        zh: "AI 社区里的讨论、反馈和社交信号。"
      }
    }
  }
};

const SOURCE_LABELS: Record<string, LocalizedText> = {
  github: { en: "GitHub Trending", zh: "GitHub 热榜" },
  arxiv: { en: "ArXiv Papers", zh: "ArXiv 论文" },
  hackernews: { en: "Hacker News", zh: "黑客新闻" },
  reddit: { en: "Reddit", zh: "Reddit" },
  linuxdo: { en: "Linux.do", zh: "Linux.do" },
  linux_do: { en: "Linux.do", zh: "Linux.do" },
  openai: { en: "OpenAI Blog", zh: "OpenAI 博客" },
  openai_blog: { en: "OpenAI Blog", zh: "OpenAI 博客" },
  anthropic: { en: "Anthropic Blog", zh: "Anthropic 博客" },
  anthropic_blog: { en: "Anthropic Blog", zh: "Anthropic 博客" },
  huggingface: { en: "Hugging Face", zh: "Hugging Face" },
  huggingface_papers: { en: "Hugging Face", zh: "Hugging Face" },
  x: { en: "X / Twitter", zh: "X / Twitter" },
  all: { en: "All Sources", zh: "全部来源" }
};

export function getUiCopy(locale: Locale): UiCopy {
  return UI_COPY[locale];
}

export function localizeText(text: LocalizedText, locale: Locale): string {
  return text[locale];
}

export function getSourceLabel(source: string, locale: Locale): string {
  const label = SOURCE_LABELS[source] ?? {
    en: source.toUpperCase(),
    zh: source.toUpperCase()
  };
  return label[locale];
}

export function getSectionCopy(section: FeedSectionKey, locale: Locale): {
  title: LocalizedText;
  description: LocalizedText;
} {
  return SECTION_COPY[section][locale];
}

export function getViewTitle(query: FeedQuery, locale: Locale): string {
  const copy = getUiCopy(locale);
  if (query.folder) {
    if (query.folder === "Inbox") {
      return copy.inbox;
    }
    return query.folder;
  }
  if (query.view === "bookmarks") {
    return copy.bookmarks;
  }
  if (query.view === "trending") {
    return copy.trending;
  }
  if (query.view === "recent") {
    return copy.recent;
  }
  if (query.view === "digest") {
    return copy.digest;
  }
  if (query.section && query.section !== "all") {
    return localizeText(getSectionCopy(query.section, locale).title, locale);
  }
  if (query.source && query.source !== "all") {
    return getSourceLabel(query.source, locale);
  }
  return copy.myFeed;
}

export function getRefreshTriggerLabel(trigger: string, locale: Locale): string {
  const labels: Record<string, { zh: string; en: string }> = {
    manual: { zh: "manual", en: "manual" },
    scheduled: { zh: "scheduled", en: "scheduled" },
    "startup-catchup": { zh: "startup-catchup", en: "startup-catchup" }
  };
  const fallback = labels[trigger] ?? { zh: trigger, en: trigger };
  return fallback[locale];
}
