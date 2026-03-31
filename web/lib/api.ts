import type { FeedItem } from "@/lib/types";

export const feedItems: FeedItem[] = [
  {
    id: "paper-1",
    source: "ArXiv",
    title: "Scaling laws for agent memory",
    summary: "AI 摘要：研究长期记忆代理在成本与稳定性之间的折中。",
    tags: ["LLM", "Memory"],
    meta: "234 citations",
    timestamp: "2h ago"
  },
  {
    id: "news-1",
    source: "AI News",
    title: "Model launches worth reading, not just scrolling",
    summary: "AI 摘要：只保留真正影响模型迭代节奏的发布与定价变动。",
    tags: ["OpenAI", "Pricing"],
    meta: "Editorial brief",
    timestamp: "5h ago"
  },
  {
    id: "github-1",
    source: "GitHub",
    title: "FluxTrace turns observability into a faster agent loop",
    summary: "AI 摘要：本周趋势仓库更偏基础设施与代理调试工具链。",
    tags: ["Tooling", "Agents"],
    meta: "1.2k stars",
    timestamp: "7h ago"
  }
];
