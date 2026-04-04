import { describe, expect, it } from "vitest";

import { buildFeedSections } from "@/lib/feed";

describe("buildFeedSections", () => {
  it("groups mixed signals into homepage sections and clusters related stories", () => {
    const sections = buildFeedSections(
      [
        {
          id: "gh-1",
          source: "github",
          sourceLabel: { en: "GitHub", zh: "GitHub" },
          title: { en: "Repo", zh: "仓库" },
          summary: { en: "Repo summary", zh: "仓库摘要" },
          tags: ["AI"],
          meta: { en: "1200 score", zh: "1200 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T09:00:00",
          url: "https://github.com/example/repo",
          bookmarked: false,
          section: "github",
          score: 1200
        },
        {
          id: "hn-1",
          source: "hackernews",
          sourceLabel: { en: "Hacker News", zh: "黑客新闻" },
          title: { en: "Discussion", zh: "讨论" },
          summary: { en: "Thread summary", zh: "讨论摘要" },
          tags: ["discussion"],
          meta: { en: "254 score", zh: "254 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T11:00:00",
          url: "https://news.ycombinator.com/",
          bookmarked: false,
          section: "community",
          score: 254
        },
        {
          id: "linux-1",
          source: "linux_do",
          sourceLabel: { en: "Linux.do", zh: "Linux.do" },
          title: { en: "Forum thread", zh: "论坛讨论" },
          summary: { en: "Community post", zh: "社区帖子" },
          tags: ["discussion"],
          meta: { en: "88 score", zh: "88 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T12:00:00",
          url: "https://linux.do/t/example",
          bookmarked: false,
          section: "community",
          score: 88
        },
        {
          id: "news-1",
          source: "openai_blog",
          sourceLabel: { en: "OpenAI Blog", zh: "OpenAI 博客" },
          title: { en: "Release note", zh: "发布说明" },
          summary: { en: "News item", zh: "新闻条目" },
          tags: ["news"],
          meta: { en: "400 score", zh: "400 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T13:00:00",
          url: "https://openai.com/blog/example",
          bookmarked: false,
          section: "news",
          score: 400
        },
        {
          id: "hn-2",
          source: "hackernews",
          sourceLabel: { en: "Hacker News", zh: "黑客新闻" },
          title: { en: "OpenAI release note lands on HN", zh: "OpenAI 发布说明登上 HN" },
          summary: { en: "Discussion about the same release note.", zh: "关于同一发布说明的讨论。" },
          tags: ["hn", "discussion"],
          meta: { en: "320 score", zh: "320 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T13:10:00",
          url: "https://news.ycombinator.com/item?id=1",
          bookmarked: false,
          section: "community",
          score: 320
        },
        {
          id: "gh-2",
          source: "github",
          sourceLabel: { en: "GitHub", zh: "GitHub" },
          title: { en: "Tooling", zh: "工具" },
          summary: { en: "Repo summary", zh: "仓库摘要" },
          tags: ["tooling"],
          meta: { en: "500 score", zh: "500 分" },
          timestamp: { en: "today", zh: "今天" },
          publishedAt: "2026-04-02T14:00:00",
          url: "https://github.com/example/tooling",
          bookmarked: false,
          section: "github",
          score: 500
        }
      ],
      "zh"
    );

    expect(sections[0].key).toBe("top-signals");
    expect(sections[0].title.zh).toBe("热点精选");
    expect(sections[0].description?.zh).toContain("高信号");
    expect(sections[0].items.some((item) => item.supportingCount && item.supportingCount > 1)).toBe(true);
    expect(sections.some((section) => section.key === "github")).toBe(true);
    const community = sections.find((section) => section.key === "community");
    expect(community).toBeDefined();
    expect(community?.items.some((item) => item.source === "linux_do")).toBe(true);
    const clusteredNews = sections
      .flatMap((section) => section.items)
      .find((item) => item.relatedSources?.some((source) => source.en === "Hacker News"));
    expect(clusteredNews?.section).toBe("news");
    expect(clusteredNews?.rankingReasons?.some((reason) => reason.en === "Cross-source momentum")).toBe(true);
    expect(clusteredNews?.supportingLinks?.some((entry) => entry.label.en === "Hacker News")).toBe(true);
  });
});
