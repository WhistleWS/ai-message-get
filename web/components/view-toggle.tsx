import React from "react";

import type { ViewMode } from "@/lib/types";

type ViewToggleProps = {
  value: ViewMode;
  onChange: (next: ViewMode) => void;
};

export default function ViewToggle({ value, onChange }: ViewToggleProps) {
  return (
    <div className="toolbar-group">
      <button
        className={`toggle-button ${value === "grid" ? "active" : ""}`}
        onClick={() => onChange("grid")}
        type="button"
      >
        Grid
      </button>
      <button
        className={`toggle-button ${value === "list" ? "active" : ""}`}
        onClick={() => onChange("list")}
        type="button"
      >
        List
      </button>
    </div>
  );
}
