import React from "react";

import type { ViewMode } from "@/lib/types";

type ViewToggleProps = {
  value: ViewMode;
  onChange: (next: ViewMode) => void;
};

export default function ViewToggle({ value, onChange }: ViewToggleProps) {
  return (
    <button
      className="toggle-button"
      onClick={() => onChange(value === "grid" ? "list" : "grid")}
      type="button"
    >
      {value === "grid" ? "Grid" : "List"}
    </button>
  );
}
