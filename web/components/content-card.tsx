import React from "react";

import type { FeedItem, Locale } from "@/lib/types";
import { getUiCopy, localizeText } from "@/lib/i18n";

type FolderOption = {
  value: string;
  label: string;
};

type ContentCardProps = {
  item: FeedItem;
  locale: Locale;
  bookmarked?: boolean;
  isSaving?: boolean;
  bookmarkFolder: string;
  bookmarkFolderOptions: FolderOption[];
  onBookmarkFolderChange: (folder: string) => void;
  onSave?: () => void;
  variant?: "default" | "featured";
};

export default function ContentCard({
  item,
  locale,
  bookmarked = false,
  isSaving = false,
  bookmarkFolder,
  bookmarkFolderOptions,
  onBookmarkFolderChange,
  onSave,
  variant = "default"
}: ContentCardProps) {
  const ui = getUiCopy(locale);
  const title = localizeText(item.title, locale);
  const source = localizeText(item.sourceLabel, locale);
  const summary = localizeText(item.summary, locale);
  const meta = localizeText(item.meta, locale);
  const timestamp = localizeText(item.timestamp, locale);
  const relatedSources = item.relatedSources?.map((label) => localizeText(label, locale)) ?? [];
  const rankingReasons = item.rankingReasons?.map((reason) => localizeText(reason, locale)) ?? [];
  const supportingLinks =
    item.supportingLinks?.map((entry) => ({
      label: localizeText(entry.label, locale),
      title: localizeText(entry.title, locale),
      url: entry.url
    })) ?? [];
  const hasStoryMeta = (item.supportingCount ?? 1) > 1 || relatedSources.length > 1 || rankingReasons.length > 0;

  return (
    <article className={`content-card${variant === "featured" ? " featured" : ""}`}>
      <div className="card-header">
        <div>
          <p className="card-source">{source}</p>
          {item.supportingCount && item.supportingCount > 1 ? (
            <p className="card-source-subtle">
              {item.supportingCount} {ui.signalCount}
            </p>
          ) : null}
        </div>
        <div className="card-actions">
          <label className="folder-picker">
            <span>{ui.folder}</span>
            <select
              aria-label={ui.folder}
              onChange={(event) => onBookmarkFolderChange(event.target.value)}
              value={bookmarkFolder}
            >
              {bookmarkFolderOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </label>
          <button
            aria-label={`${bookmarked ? ui.bookmarked : ui.bookmark} ${title}`}
            className={`save-button${bookmarked ? " saved" : ""}`}
            disabled={isSaving}
            onClick={onSave}
            type="button"
          >
            {bookmarked ? ui.bookmarked : isSaving ? ui.saving : ui.bookmark}
          </button>
        </div>
      </div>
      <h2>
        <a href={item.url} rel="noreferrer" target="_blank">
          {title}
        </a>
      </h2>
      <p className="card-summary">{summary}</p>
      {hasStoryMeta ? (
        <div className="story-meta">
          {relatedSources.length > 1 ? (
            <div className="tag-row">
              {relatedSources.map((label) => (
                <span className="tag-chip" key={label}>
                  {label}
                </span>
              ))}
            </div>
          ) : null}
          {rankingReasons.length > 0 ? (
            <div className="story-reasons">
              <span className="story-reasons-label">{ui.whyItMatters}</span>
              <div className="tag-row">
                {rankingReasons.map((reason) => (
                  <span className="tag-chip" key={reason}>
                    {reason}
                  </span>
                ))}
              </div>
            </div>
          ) : null}
          {supportingLinks.length > 0 ? (
            <div className="story-reasons">
              <span className="story-reasons-label">{ui.sourceCoverage}</span>
              <div className="coverage-links">
                {supportingLinks.map((entry) => (
                  <a
                    className="coverage-link"
                    href={entry.url}
                    key={`${entry.label}-${entry.url}`}
                    rel="noreferrer"
                    target="_blank"
                    title={entry.title}
                  >
                    {entry.label}
                  </a>
                ))}
              </div>
            </div>
          ) : null}
        </div>
      ) : null}
      <div className="card-footer">
        <div className="tag-row">
          {item.tags.map((tag) => (
            <span className="tag-chip" key={tag}>
              {tag}
            </span>
          ))}
        </div>
        <div className="card-meta">
          <span>{meta}</span>
          <span>{timestamp}</span>
        </div>
      </div>
    </article>
  );
}
