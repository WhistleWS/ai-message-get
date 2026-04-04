import React from "react";

import { getUiCopy } from "@/lib/i18n";
import type { DailyDigest, Locale } from "@/lib/types";

type DailyDigestPanelProps = {
  digest: DailyDigest | null;
  locale: Locale;
};

export default function DailyDigestPanel({ digest, locale }: DailyDigestPanelProps) {
  const ui = getUiCopy(locale);

  return (
    <section className="daily-digest-panel">
      <div className="daily-digest-header">
        <p className="panel-title">{ui.dailyDigest}</p>
        {digest ? <span className="digest-date">{digest.digestDate}</span> : null}
      </div>
      {digest ? (
        <>
          <h2>{digest.title}</h2>
          <p className="daily-digest-summary">{digest.summary}</p>
          {digest.highlights.length > 0 ? (
            <ul className="daily-digest-list">
              {digest.highlights.map((highlight) => (
                <li key={highlight}>{highlight}</li>
              ))}
            </ul>
          ) : null}
        </>
      ) : (
        <p className="daily-digest-empty">
          {locale === "zh" ? "今天的摘要会在拉新完成后自动生成。" : "Today's digest will appear after the refresh finishes."}
        </p>
      )}
    </section>
  );
}
