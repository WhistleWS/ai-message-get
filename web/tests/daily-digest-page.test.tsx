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
