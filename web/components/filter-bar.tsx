import React from "react";

import type { SortMode, SourceFilter, ViewMode } from "@/lib/types";

import ViewToggle from "@/components/view-toggle";

type FilterBarProps = {
  activeSource: SourceFilter;
  activeSort: SortMode;
  viewMode: ViewMode;
  onChangeSource: (next: SourceFilter) => void;
  onChangeSort: (next: SortMode) => void;
  onChangeView: (next: ViewMode) => void;
};

const sourceOptions: { label: string; value: SourceFilter }[] = [
  { label: "All Sources", value: "all" },
  { label: "GitHub", value: "github" },
  { label: "ArXiv", value: "arxiv" },
  { label: "Hacker News", value: "hackernews" }
];

const sortOptions: { label: string; value: SortMode }[] = [
  { label: "Newest", value: "newest" },
  { label: "Popular", value: "popular" }
];

export default function FilterBar({
  activeSource,
  activeSort,
  viewMode,
  onChangeSource,
  onChangeSort,
  onChangeView
}: FilterBarProps) {
  return (
    <div className="filter-bar">
      <div className="toolbar-group">
        {sourceOptions.map((option) => (
          <button
            className={`toolbar-pill${activeSource === option.value ? " active" : ""}`}
            key={option.value}
            onClick={() => onChangeSource(option.value)}
            type="button"
          >
            {option.label}
          </button>
        ))}
      </div>
      <div className="toolbar-actions">
        <div className="toolbar-group">
          {sortOptions.map((option) => (
            <button
              className={`toolbar-pill${activeSort === option.value ? " active" : ""}`}
              key={option.value}
              onClick={() => onChangeSort(option.value)}
              type="button"
            >
              {option.label}
            </button>
          ))}
        </div>
        <ViewToggle value={viewMode} onChange={onChangeView} />
      </div>
    </div>
  );
}
