import React from "react";
import { render, screen } from "@testing-library/react";

import ContentCard from "@/components/content-card";

it("renders a bilingual content card with bookmark action", () => {
  render(
    <ContentCard
      bookmarkFolder="Inbox"
      bookmarkFolderOptions={[{ label: "Inbox", value: "Inbox" }]}
      item={{
        id: "arxiv-1",
        source: "arxiv",
        sourceLabel: { en: "ArXiv Papers", zh: "ArXiv 论文" },
        title: { en: "Scaling laws for agent memory", zh: "Agent 记忆的缩放定律" },
        summary: { en: "Studies memory tradeoffs for long-running agents.", zh: "研究长周期 agent 的记忆权衡。" },
        tags: ["LLM", "Memory"],
        meta: { en: "234 score", zh: "234 分" },
        timestamp: { en: "2h ago", zh: "2 小时前" },
        publishedAt: "2026-04-02T09:00:00",
        url: "https://arxiv.org/abs/2603.00001",
        bookmarked: false,
        section: "papers",
        score: 234,
        supportingCount: 3,
        relatedSources: [
          { en: "ArXiv Papers", zh: "ArXiv 论文" },
          { en: "Hacker News", zh: "黑客新闻" },
          { en: "Reddit", zh: "Reddit" }
        ],
        rankingReasons: [
          { en: "Cross-source momentum", zh: "多源共振" },
          { en: "High engagement", zh: "社区热度高" }
        ],
        supportingLinks: [
          {
            label: { en: "Hacker News", zh: "黑客新闻" },
            title: { en: "HN discussion", zh: "HN 讨论" },
            url: "https://news.ycombinator.com/item?id=1"
          },
          {
            label: { en: "Reddit", zh: "Reddit" },
            title: { en: "Reddit thread", zh: "Reddit 讨论串" },
            url: "https://reddit.com/r/LocalLLaMA/comments/1"
          }
        ]
      }}
      locale="zh"
      onBookmarkFolderChange={() => {}}
    />
  );

  expect(screen.getByText("Agent 记忆的缩放定律")).toBeInTheDocument();
  expect(screen.getByText("研究长周期 agent 的记忆权衡。")).toBeInTheDocument();
  expect(screen.getByRole("combobox", { name: "目录" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "收藏 Agent 记忆的缩放定律" })).toBeInTheDocument();
  expect(screen.getByText("3 条信号")).toBeInTheDocument();
  expect(screen.getByText("上榜原因")).toBeInTheDocument();
  expect(screen.getByText("多源共振")).toBeInTheDocument();
  expect(screen.getByText("来源覆盖")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "黑客新闻" })).toHaveAttribute(
    "href",
    "https://news.ycombinator.com/item?id=1"
  );
});
