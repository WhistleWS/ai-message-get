"use client";

import React from "react";
import { useState } from "react";

import ContentCard from "@/components/content-card";
import FilterBar from "@/components/filter-bar";
import Header from "@/components/header";
import Sidebar from "@/components/sidebar";
import StatsPanel from "@/components/stats-panel";
import { feedItems } from "@/lib/api";
import type { ViewMode } from "@/lib/types";

export default function HomePage() {
  const [viewMode, setViewMode] = useState<ViewMode>("grid");

  return (
    <main className="shell">
      <Sidebar />

      <section className="content">
        <Header />
        <FilterBar onChange={setViewMode} value={viewMode} />

        <section className="content-meta">
          <StatsPanel />
          <a className="archive-link" href="/archive/2026-03-31">
            Open archive snapshot
          </a>
        </section>

        <div className={viewMode === "grid" ? "card-grid" : "card-list"}>
          {feedItems.map((item) => (
            <ContentCard
              key={item.id}
              meta={item.meta}
              source={item.source}
              summary={item.summary}
              tags={item.tags}
              timestamp={item.timestamp}
              title={item.title}
            />
          ))}
        </div>
      </section>
    </main>
  );
}
