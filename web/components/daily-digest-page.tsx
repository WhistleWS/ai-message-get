import React from "react";

import { getUiCopy } from "@/lib/i18n";
import type { DailyDigest, Locale } from "@/lib/types";

type DailyDigestPageProps = {
  digest: DailyDigest | null;
  locale: Locale;
  bookmarkedIds?: Set<string>;
  savingId?: string | null;
  onBookmark?: (itemId: string) => void;
};

function formatDigestTimestamp(value: string, locale: Locale): string {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat(locale === "zh" ? "zh-CN" : "en-US", {
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  }).format(parsed);
}

export default function DailyDigestPage({
  digest,
  locale,
  bookmarkedIds = new Set(),
  savingId = null,
  onBookmark
}: DailyDigestPageProps) {
  const ui = getUiCopy(locale);

  if (!digest) {
    return (
      <section className="digest-page empty-state">
        <p className="panel-title">{ui.dailyDigest}</p>
        <p>{ui.digestEmpty}</p>
      </section>
    );
  }

  return (
    <section className="digest-page">
      <div className="digest-hero">
        <div>
          <p className="panel-title">{ui.dailyDigest}</p>
          <h2>{digest.title}</h2>
        </div>
        <span className="digest-date-pill">{digest.digestDate}</span>
      </div>

      <p className="digest-standfirst">{digest.summary}</p>
      <p className="digest-detail">{digest.detailSummary}</p>

      <div className="digest-meta-grid">
        <section className="digest-meta-card">
          <p className="panel-title">{ui.digestTopSources}</p>
          <div className="digest-source-list">
            {digest.sources.map((source) => (
              <span className="digest-source-chip" key={source.key}>
                {source.label}
                <strong>{source.count}</strong>
              </span>
            ))}
          </div>
        </section>

        <section className="digest-meta-card">
          <p className="panel-title">{ui.digestHighlights}</p>
          <ul className="digest-highlight-list">
            {digest.highlights.map((highlight) => (
              <li key={highlight}>{highlight}</li>
            ))}
          </ul>
        </section>
      </div>

      <section className="digest-section-stack">
        <div className="digest-section-header">
          <div>
            <p className="panel-title">{ui.digestDetailHeading}</p>
          </div>
          <span className="section-count">{digest.itemCount}</span>
        </div>

        {digest.sections.map((section) => (
          <article className="digest-section-card" key={section.key}>
            <div className="digest-section-topline">
              <div>
                <p className="panel-title">{section.title}</p>
                <p className="section-description">{section.summary}</p>
              </div>
              <span className="section-count">{section.count}</span>
            </div>

            <div className="digest-entry-list">
              {section.items.map((item) => (
                <article className="digest-entry" key={item.id}>
                  <div className="digest-entry-header">
                    <div className="digest-entry-heading">
                      <strong>
                        <a href={item.url} rel="noreferrer" target="_blank">
                          {item.title}
                        </a>
                      </strong>
                      <span>{item.sourceLabel}</span>
                    </div>
                    <button
                      aria-label={`${bookmarkedIds.has(item.id) ? ui.bookmarked : ui.bookmark} ${item.title}`}
                      className={`save-button digest-save-button${bookmarkedIds.has(item.id) ? " saved" : ""}`}
                      disabled={savingId === item.id}
                      onClick={() => onBookmark?.(item.id)}
                      type="button"
                    >
                      {bookmarkedIds.has(item.id) ? ui.bookmarked : savingId === item.id ? ui.saving : ui.bookmark}
                    </button>
                  </div>
                  <p className="digest-entry-summary">{item.summary}</p>
                  <small>{formatDigestTimestamp(item.publishedAt, locale)}</small>
                </article>
              ))}
            </div>
          </article>
        ))}
      </section>
    </section>
  );
}
