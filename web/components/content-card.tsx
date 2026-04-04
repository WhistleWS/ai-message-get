import React from "react";

type ContentCardProps = {
  title: string;
  source: string;
  summary: string;
  tags: string[];
  meta: string;
  timestamp: string;
  url: string;
  bookmarked?: boolean;
  isSaving?: boolean;
  onSave?: () => void;
};

export default function ContentCard({
  title,
  source,
  summary,
  tags,
  meta,
  timestamp,
  url,
  bookmarked = false,
  isSaving = false,
  onSave
}: ContentCardProps) {
  return (
    <article className="content-card">
      <div className="card-header">
        <p className="card-source">{source}</p>
        <button
          aria-label={`${bookmarked ? "Saved" : "Save"} ${title}`}
          className={`save-button${bookmarked ? " saved" : ""}`}
          disabled={isSaving}
          onClick={onSave}
          type="button"
        >
          {bookmarked ? "Saved" : isSaving ? "Saving" : "Save"}
        </button>
      </div>
      <h2>
        <a href={url} rel="noreferrer" target="_blank">
          {title}
        </a>
      </h2>
      <p className="card-summary">{summary}</p>
      <div className="card-footer">
        <div className="tag-row">
          {tags.map((tag) => (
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
