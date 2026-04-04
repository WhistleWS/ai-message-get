import React from "react";

import type { FeedView, FolderSummary, SourceFilter } from "@/lib/types";

type SidebarProps = {
  activeSource: SourceFilter;
  activeView: FeedView;
  activeFolder?: string;
  folders: FolderSummary[];
  onSelectView: (view: FeedView) => void;
  onSelectSource: (source: SourceFilter) => void;
  onSelectBookmarks: (folder?: string) => void;
};

export default function Sidebar({
  activeSource,
  activeView,
  activeFolder,
  folders,
  onSelectView,
  onSelectSource,
  onSelectBookmarks
}: SidebarProps) {
  return (
    <aside className="sidebar">
      <div>
        <p className="brand">PULSE AI</p>
        <nav className="sidebar-nav" aria-label="Primary">
          <a
            aria-current={activeView === "feed" ? "page" : undefined}
            className={activeView === "feed" ? "active" : ""}
            href="/"
            onClick={(event) => {
              event.preventDefault();
              onSelectView("feed");
            }}
          >
            My Feed
          </a>
          <a
            aria-current={activeView === "trending" ? "page" : undefined}
            className={activeView === "trending" ? "active" : ""}
            href="/?view=trending&sort=popular"
            onClick={(event) => {
              event.preventDefault();
              onSelectView("trending");
            }}
          >
            Trending
          </a>
          <a
            aria-current={activeView === "recent" ? "page" : undefined}
            className={activeView === "recent" ? "active" : ""}
            href="/?view=recent&window=recent"
            onClick={(event) => {
              event.preventDefault();
              onSelectView("recent");
            }}
          >
            Recent
          </a>
        </nav>
      </div>

      <div className="sidebar-stack">
        <section className="sidebar-panel">
          <p className="panel-title">Sources</p>
          <ul>
            <li className={activeSource === "hackernews" ? "active" : ""}>
              <button onClick={() => onSelectSource("hackernews")} type="button">
                Hacker News
              </button>
            </li>
            <li className={activeSource === "arxiv" ? "active" : ""}>
              <button onClick={() => onSelectSource("arxiv")} type="button">
                ArXiv Papers
              </button>
            </li>
            <li className={activeSource === "github" ? "active" : ""}>
              <button onClick={() => onSelectSource("github")} type="button">
                GitHub Trending
              </button>
            </li>
          </ul>
        </section>

        <section className="sidebar-panel">
          <p className="panel-title">My Space</p>
          <ul>
            <li className={activeView === "bookmarks" && !activeFolder ? "active" : ""}>
              <button onClick={() => onSelectBookmarks()} type="button">
                Bookmarks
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
