import React from "react";

import { getRefreshTriggerLabel, getUiCopy } from "@/lib/i18n";
import type { Locale, RefreshRun } from "@/lib/types";

type RefreshLogPanelProps = {
  locale: Locale;
  runs: RefreshRun[];
  formatTimestamp: (value: string) => string;
};

export default function RefreshLogPanel({ locale, runs, formatTimestamp }: RefreshLogPanelProps) {
  const ui = getUiCopy(locale);

  return (
    <section className="refresh-log-panel">
      <div className="refresh-log-header">
        <p className="panel-title">{ui.recentRuns}</p>
        <span className="refresh-log-count">{runs.length}</span>
      </div>

      {runs.length > 0 ? (
        <ul className="refresh-log-list">
          {runs.map((run, index) => (
            <li className="refresh-log-item" key={`${run.trigger}-${run.startedAt}-${index}`}>
              <div>
                <strong>{getRefreshTriggerLabel(run.trigger, locale)}</strong>
                <span>{formatTimestamp(run.startedAt)}</span>
              </div>
              <div>
                <strong>{run.status === "success" ? ui.refreshSuccess : ui.refreshFailed}</strong>
                <span>{run.ingested}</span>
              </div>
            </li>
          ))}
        </ul>
      ) : (
        <p className="refresh-log-empty">{ui.noRuns}</p>
      )}
    </section>
  );
}
