import React from "react";

import type { FeedStats } from "@/lib/types";

type StatsPanelProps = {
  stats: FeedStats;
};

export default function StatsPanel({ stats }: StatsPanelProps) {
  return (
    <section className="stats-panel">
      <div>
        <p className="panel-title">Today</p>
        <strong>
          {stats.todayItems} / {stats.totalItems}
        </strong>
      </div>
      <div className="stats-grid">
        <div>
          <span>Sources</span>
          <strong>{stats.sources}</strong>
        </div>
        <div>
          <span>Bookmarks</span>
          <strong>{stats.bookmarks}</strong>
        </div>
      </div>
    </section>
  );
}
