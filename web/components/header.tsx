import React from "react";

export default function Header() {
  return (
    <header className="topbar">
      <div>
        <p className="eyebrow">Local-first intelligence board</p>
        <h1>My Feed</h1>
      </div>
      <div className="search-shell">
        <span className="search-icon">/</span>
        <span>Search topics, papers, or repos...</span>
      </div>
    </header>
  );
}
