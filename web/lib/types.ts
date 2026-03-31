export type ViewMode = "grid" | "list";

export type FeedItem = {
  id: string;
  source: string;
  title: string;
  summary: string;
  tags: string[];
  meta: string;
  timestamp: string;
};
