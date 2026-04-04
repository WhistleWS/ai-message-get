import React from "react";

import { getUiCopy } from "@/lib/i18n";
import type { FeedStats, Locale, SourceHealthSummary } from "@/lib/types";

type StatsPanelProps = {
  stats: FeedStats;
  locale: Locale;
  sourceHealth: SourceHealthSummary;
  lastRefreshText: string;
};

export default function StatsPanel({ stats, locale, sourceHealth, lastRefreshText }: StatsPanelProps) {
  const ui = getUiCopy(locale);
  const healthNote =
    sourceHealth.total === 0
      ? ui.allLive
      : sourceHealth.authRequired > 0
        ? `${sourceHealth.authRequired} ${ui.authRequired}`
        : ui.allLive;

  return (
    <section className="stats-panel">
      <div>
        <p className="panel-title">{ui.todayCoverage}</p>
        <strong>
          {stats.todayItems} / {stats.totalItems}
        </strong>
      </div>
      <div className="stats-grid">
        <div>
          <span>{ui.sourceCount}</span>
          <strong>{stats.sources}</strong>
        </div>
        <div>
          <span>{ui.bookmarkCount}</span>
          <strong>{stats.bookmarks}</strong>
        </div>
      </div>
      <div className="source-health">
        <span>{ui.sourceHealth}</span>
        <strong>
          {sourceHealth.enabled} / {sourceHealth.total}
        </strong>
        <small>{healthNote}</small>
      </div>
      <div className="last-refresh">
        <span>{ui.lastRefresh}</span>
        <strong>{lastRefreshText}</strong>
      </div>
    </section>
  );
}
