import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";

import DailyDigestPage from "@/components/daily-digest-page";
import type { DailyDigest } from "@/lib/types";

const digest: DailyDigest = {
  digestDate: "2026-04-04",
  title: "每日 AI 摘要 · 2026-04-04",
  summary: "今日共汇总 12 条新信号。",
  detailSummary: "今天的重点围绕 GitHub 热榜、OpenAI 博客与社区讨论展开。",
  titleEn: "Daily AI Brief · 2026-04-04",
  titleZh: "每日 AI 摘要 · 2026-04-04",
  summaryEn: "Collected 12 fresh signals.",
  summaryZh: "今日共汇总 12 条新信号。",
  highlights: ["GitHub 热榜出现新的 agent 项目"],
  highlightsEn: ["A new agent project entered GitHub trending"],
  highlightsZh: ["GitHub 热榜出现新的 agent 项目"],
  sources: [{ key: "github", label: "GitHub 热榜", count: 4 }],
  sections: [
    {
      key: "community",
      title: "社区",
      summary: "社区方向今天集中在真实用户反馈和工具实战。",
      count: 6,
      items: [
        {
          id: "community-1",
          title: "社区热议新的编程工作流",
          summary: "社区里围绕新的工作流工具展开了集中讨论，重点是成本、稳定性和替代方案。",
          source: "linux_do",
          sourceLabel: "Linux.do",
          url: "https://linux.do/t/topic/1",
          publishedAt: "2026-04-04T07:30:00"
        }
      ]
    },
    {
      key: "github",
      title: "GitHub",
      summary: "GitHub 方向今天集中在 agent 和工程化工具。",
      count: 1,
      items: [
        {
          id: "gh-1",
          title: "GitHub 热榜出现新的 agent 项目",
          summary: "今天 GitHub 热榜里出现了一个新的 agent 项目，重点在工作流编排和自动化协作，适合关注 agent 工程化的人继续跟进。",
          source: "github",
          sourceLabel: "GitHub 热榜",
          url: "https://github.com/example/repo",
          publishedAt: "2026-04-04T08:00:00"
        }
      ]
    },
    {
      key: "news",
      title: "资讯",
      summary: "资讯方向聚焦模型发布与产品更新。",
      count: 5,
      items: [
        {
          id: "news-1",
          title: "OpenAI 更新团队版价格",
          summary: "团队版计费策略调整，适合关注成本和用量管理的人继续跟进。",
          source: "openai_blog",
          sourceLabel: "OpenAI 博客",
          url: "https://openai.com/news/1",
          publishedAt: "2026-04-04T06:00:00"
        }
      ]
    },
    {
      key: "papers",
      title: "论文",
      summary: "论文方向今天有新的推理效率结果。",
      count: 3,
      items: [
        {
          id: "paper-1",
          title: "新的推理效率论文",
          summary: "论文聚焦更低成本的推理路径设计，适合继续看方法细节。",
          source: "arxiv",
          sourceLabel: "ArXiv 论文",
          url: "https://arxiv.org/abs/2604.00001",
          publishedAt: "2026-04-04T05:00:00"
        }
      ]
    }
  ],
  itemCount: 12,
  sourceCount: 3
};

it("shows digest item summaries as full text and exposes a bookmark action", async () => {
  const user = userEvent.setup();
  const onBookmark = vi.fn();

  render(<DailyDigestPage digest={digest} locale="zh" onBookmark={onBookmark} bookmarkedIds={new Set()} savingId={null} />);

  expect(
    screen.getByText("今天 GitHub 热榜里出现了一个新的 agent 项目，重点在工作流编排和自动化协作，适合关注 agent 工程化的人继续跟进。")
  ).toBeInTheDocument();

  await user.click(screen.getByRole("button", { name: "收藏 GitHub 热榜出现新的 agent 项目" }));

  expect(onBookmark).toHaveBeenCalledWith("gh-1");
});

it("renders digest sections in backend-provided order", () => {
  render(<DailyDigestPage digest={digest} locale="zh" bookmarkedIds={new Set()} savingId={null} />);

  const headings = screen
    .getAllByText(/社区|GitHub|资讯|论文/)
    .map((node) => node.textContent)
    .filter((value) => value === "社区" || value === "GitHub" || value === "资讯" || value === "论文");

  expect(headings).toEqual(["社区", "GitHub", "资讯", "论文"]);
});
