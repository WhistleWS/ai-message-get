import React from "react";

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div>
        <p className="brand">PULSE AI</p>
        <nav className="sidebar-nav" aria-label="Primary">
          <a className="active" href="/">
            My Feed
          </a>
          <a href="/">Trending</a>
          <a href="/">Recent</a>
        </nav>
      </div>

      <div className="sidebar-stack">
        <section className="sidebar-panel">
          <p className="panel-title">Sources</p>
          <ul>
            <li>AI News</li>
            <li>ArXiv Papers</li>
            <li>GitHub Trending</li>
          </ul>
        </section>

        <section className="sidebar-panel">
          <p className="panel-title">My Space</p>
          <ul>
            <li>Bookmarks</li>
            <li>LLM</li>
            <li>Frontend</li>
            <li>Career</li>
          </ul>
        </section>
      </div>
    </aside>
  );
}
