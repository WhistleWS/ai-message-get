import React from "react";
import { render, screen } from "@testing-library/react";

import Sidebar from "@/components/sidebar";

it("renders bilingual navigation, sections, and my space controls", () => {
  render(
    <Sidebar
      activeSource="all"
      activeView="feed"
      activeSection="all"
      folders={[{ id: "llm", name: "LLM", count: 1 }]}
      locale="zh"
      onSelectBookmarks={() => {}}
      onSelectSection={() => {}}
      onSelectSource={() => {}}
      onSelectView={() => {}}
    />
  );

  expect(screen.getByRole("link", { name: "我的订阅" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "今日摘要" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "GitHub 热榜" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Linux.do" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "热点精选" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "收藏" })).toBeInTheDocument();
});
