import React from "react";

import type { ViewMode } from "@/lib/types";

import ViewToggle from "@/components/view-toggle";

type FilterBarProps = {
  value: ViewMode;
  onChange: (next: ViewMode) => void;
};

export default function FilterBar({ value, onChange }: FilterBarProps) {
  return (
    <div className="filter-bar">
      <div className="toolbar-group">
        <span className="toolbar-pill">All Sources</span>
        <span className="toolbar-pill">Trending</span>
        <span className="toolbar-pill">AI Score</span>
      </div>
      <ViewToggle value={value} onChange={onChange} />
    </div>
  );
}
