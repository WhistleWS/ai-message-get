import React from "react";

type ContentCardProps = {
  title: string;
  source: string;
  summary: string;
  tags: string[];
  meta: string;
  timestamp: string;
};

export default function ContentCard({
  title,
  source,
  summary,
  tags,
  meta,
  timestamp
}: ContentCardProps) {
  return (
    <article className="content-card">
      <div className="card-header">
        <p className="card-source">{source}</p>
        <button aria-label={`Save ${title}`} className="save-button" type="button">
          Save
        </button>
      </div>
      <h2>{title}</h2>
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
