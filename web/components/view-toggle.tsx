import React from "react";

import type { ViewMode } from "@/lib/types";

type ViewToggleProps = {
  value: ViewMode;
  onChange: (next: ViewMode) => void;
  labels?: {
    grid: string;
    list: string;
  };
};

export default function ViewToggle({
  value,
  onChange,
  labels = { grid: "Grid", list: "List" }
}: ViewToggleProps) {
  return (
    <div className="toolbar-group">
      <button
        className={`toggle-button ${value === "grid" ? "active" : ""}`}
        onClick={() => onChange("grid")}
        type="button"
      >
        {labels.grid}
      </button>
      <button
        className={`toggle-button ${value === "list" ? "active" : ""}`}
        onClick={() => onChange("list")}
        type="button"
      >
        {labels.list}
      </button>
    </div>
  );
}
