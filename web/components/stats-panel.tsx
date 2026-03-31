import React from "react";

export default function StatsPanel() {
  return (
    <section className="stats-panel">
      <div>
        <p className="panel-title">Stats</p>
        <strong>Read 12 / 45</strong>
      </div>
      <div className="stats-grid">
        <div>
          <span>API Cost</span>
          <strong>$0.05/day</strong>
        </div>
        <div>
          <span>Bookmarks</span>
          <strong>18 items</strong>
        </div>
      </div>
    </section>
  );
}
