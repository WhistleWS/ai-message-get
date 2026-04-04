import React from "react";

import { getSourceLabel, getUiCopy } from "@/lib/i18n";
import { THEME_OPTIONS } from "@/lib/themes";
import type { SortMode, SourceFilter, ThemeName, ViewMode } from "@/lib/types";

import ViewToggle from "@/components/view-toggle";
import type { Locale } from "@/lib/types";

type FilterBarProps = {
  activeSource: SourceFilter;
  activeSort: SortMode;
  activeTheme: ThemeName;
  viewMode: ViewMode;
  showFeedControls?: boolean;
  locale: Locale;
  onChangeSource: (next: SourceFilter) => void;
  onChangeSort: (next: SortMode) => void;
  onChangeTheme: (next: ThemeName) => void;
  onChangeView: (next: ViewMode) => void;
  onChangeLocale: (next: Locale) => void;
};

export default function FilterBar({
  activeSource,
  activeSort,
  activeTheme,
  viewMode,
  showFeedControls = true,
  locale,
  onChangeSource,
  onChangeSort,
  onChangeTheme,
  onChangeView,
  onChangeLocale
}: FilterBarProps) {
  const ui = getUiCopy(locale);
  const sourceOptions: { label: string; value: SourceFilter }[] = [
    { label: ui.allSources, value: "all" },
    { label: getSourceLabel("github", locale), value: "github" },
    { label: getSourceLabel("arxiv", locale), value: "arxiv" },
    { label: getSourceLabel("hackernews", locale), value: "hackernews" },
    { label: getSourceLabel("openai", locale), value: "openai" },
    { label: getSourceLabel("anthropic", locale), value: "anthropic" },
    { label: getSourceLabel("huggingface", locale), value: "huggingface" },
    { label: getSourceLabel("reddit", locale), value: "reddit" },
    { label: getSourceLabel("linuxdo", locale), value: "linuxdo" },
    { label: getSourceLabel("x", locale), value: "x" }
  ];

  const sortOptions: { label: string; value: SortMode }[] = [
    { label: ui.newest, value: "newest" },
    { label: ui.popular, value: "popular" }
  ];

  return (
    <div className="filter-bar">
      {showFeedControls ? (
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
      ) : (
        <div className="toolbar-group toolbar-group-muted">
          <span className="toolbar-label">{ui.dailyDigest}</span>
        </div>
      )}
      <div className="toolbar-actions">
        {showFeedControls ? (
          <>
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
            <ViewToggle
              labels={{ grid: ui.grid, list: ui.list }}
              value={viewMode}
              onChange={onChangeView}
            />
          </>
        ) : null}
        <div className="theme-toggle" role="group" aria-label={ui.themeLabel}>
          {THEME_OPTIONS.map((option) => (
            <button
              aria-label={`${ui.themeLabel} ${option.label[locale]}`}
              className={`theme-button${activeTheme === option.value ? " active" : ""}`}
              key={option.value}
              onClick={() => onChangeTheme(option.value)}
              title={option.label[locale]}
              type="button"
            >
              <span aria-hidden="true" className={option.dotClassName} />
            </button>
          ))}
        </div>
        <div className="language-toggle" role="group" aria-label={ui.languageLabel}>
          <button
            className={`toggle-button${locale === "zh" ? " active" : ""}`}
            onClick={() => onChangeLocale("zh")}
            type="button"
          >
            {ui.zh}
          </button>
          <button
            className={`toggle-button${locale === "en" ? " active" : ""}`}
            onClick={() => onChangeLocale("en")}
            type="button"
          >
            {ui.en}
          </button>
        </div>
      </div>
    </div>
  );
}
