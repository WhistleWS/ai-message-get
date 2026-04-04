import React from "react";

import { getSectionCopy, getSourceLabel, getUiCopy } from "@/lib/i18n";
import type {
  FeedSectionKey,
  FeedView,
  FolderSummary,
  Locale,
  SourceFilter
} from "@/lib/types";

type SidebarProps = {
  activeSource: SourceFilter;
  activeView: FeedView;
  activeSection?: FeedSectionKey | "all";
  activeFolder?: string;
  folders: FolderSummary[];
  locale: Locale;
  onSelectView: (view: FeedView) => void;
  onSelectSource: (source: SourceFilter) => void;
  onSelectBookmarks: (folder?: string) => void;
  onSelectSection: (section: FeedSectionKey | "all") => void;
};

export default function Sidebar({
  activeSource,
  activeView,
  activeSection = "all",
  activeFolder,
  folders,
  locale,
  onSelectView,
  onSelectSource,
  onSelectBookmarks,
  onSelectSection
}: SidebarProps) {
  const ui = getUiCopy(locale);
  const sectionOptions: Array<FeedSectionKey | "all"> = [
    "all",
    "top-signals",
    "news",
    "papers",
    "github",
    "community"
  ];
  const langQuery = locale === "en" ? "&lang=en" : "";

  return (
    <aside className="sidebar">
      <div>
        <p className="brand">PULSE AI</p>
        <nav className="sidebar-nav" aria-label="Primary">
          <a
            aria-current={activeView === "feed" ? "page" : undefined}
            className={activeView === "feed" ? "active" : ""}
            href={locale === "en" ? "/?lang=en" : "/"}
            onClick={(event) => {
              event.preventDefault();
              onSelectView("feed");
            }}
          >
            {ui.myFeed}
          </a>
          <a
            aria-current={activeView === "digest" ? "page" : undefined}
            className={activeView === "digest" ? "active" : ""}
            href={`/?view=digest${langQuery}`}
            onClick={(event) => {
              event.preventDefault();
              onSelectView("digest");
            }}
          >
            {ui.digest}
          </a>
          <a
            aria-current={activeView === "trending" ? "page" : undefined}
            className={activeView === "trending" ? "active" : ""}
            href={`/?view=trending&sort=popular${langQuery}`}
            onClick={(event) => {
              event.preventDefault();
              onSelectView("trending");
            }}
          >
            {ui.trending}
          </a>
          <a
            aria-current={activeView === "recent" ? "page" : undefined}
            className={activeView === "recent" ? "active" : ""}
            href={`/?view=recent&window=recent${langQuery}`}
            onClick={(event) => {
              event.preventDefault();
              onSelectView("recent");
            }}
          >
            {ui.recent}
          </a>
        </nav>
      </div>

      <div className="sidebar-stack">
        <section className="sidebar-panel">
          <p className="panel-title">{ui.sources}</p>
          <ul>
            <li className={activeSource === "hackernews" ? "active" : ""}>
              <button onClick={() => onSelectSource("hackernews")} type="button">
                {getSourceLabel("hackernews", locale)}
              </button>
            </li>
            <li className={activeSource === "arxiv" ? "active" : ""}>
              <button onClick={() => onSelectSource("arxiv")} type="button">
                {getSourceLabel("arxiv", locale)}
              </button>
            </li>
            <li className={activeSource === "github" ? "active" : ""}>
              <button onClick={() => onSelectSource("github")} type="button">
                {getSourceLabel("github", locale)}
              </button>
            </li>
            <li className={activeSource === "openai" ? "active" : ""}>
              <button onClick={() => onSelectSource("openai")} type="button">
                {getSourceLabel("openai", locale)}
              </button>
            </li>
            <li className={activeSource === "anthropic" ? "active" : ""}>
              <button onClick={() => onSelectSource("anthropic")} type="button">
                {getSourceLabel("anthropic", locale)}
              </button>
            </li>
            <li className={activeSource === "huggingface" ? "active" : ""}>
              <button onClick={() => onSelectSource("huggingface")} type="button">
                {getSourceLabel("huggingface", locale)}
              </button>
            </li>
            <li className={activeSource === "reddit" ? "active" : ""}>
              <button onClick={() => onSelectSource("reddit")} type="button">
                {getSourceLabel("reddit", locale)}
              </button>
            </li>
            <li className={activeSource === "linuxdo" ? "active" : ""}>
              <button onClick={() => onSelectSource("linuxdo")} type="button">
                {getSourceLabel("linuxdo", locale)}
              </button>
            </li>
            <li className={activeSource === "x" ? "active" : ""}>
              <button onClick={() => onSelectSource("x")} type="button">
                {getSourceLabel("x", locale)}
              </button>
            </li>
          </ul>
        </section>

        <section className="sidebar-panel">
          <p className="panel-title">{ui.sections}</p>
          <ul>
            {sectionOptions.map((section) => (
              <li className={activeSection === section ? "active" : ""} key={section}>
                <button onClick={() => onSelectSection(section)} type="button">
                  {section === "all"
                    ? ui.allSections
                    : getSectionCopy(section, locale).title[locale]}
                </button>
              </li>
            ))}
          </ul>
        </section>

        <section className="sidebar-panel">
          <p className="panel-title">{ui.mySpace}</p>
          <ul>
            <li className={activeView === "bookmarks" && !activeFolder ? "active" : ""}>
              <button onClick={() => onSelectBookmarks()} type="button">
                {ui.bookmarks}
              </button>
            </li>
            {folders.map((folder) => (
              <li className={activeFolder === folder.name ? "active" : ""} key={folder.id}>
                <button onClick={() => onSelectBookmarks(folder.name)} type="button">
                  {folder.name}
                </button>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </aside>
  );
}
