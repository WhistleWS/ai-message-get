import React from "react";

import ContentCard from "@/components/content-card";
import { fetchArchive } from "@/lib/api";

type ArchivePageProps = {
  params: Promise<{
    date: string;
  }>;
};

export default async function ArchivePage({ params }: ArchivePageProps) {
  const { date } = await params;
  const items = await fetchArchive(date).catch(() => []);
  const formatted = date.replace(/-/g, ". ");

  return (
    <main className="archive-shell">
      <p className="eyebrow">Archive</p>
      <h1>{formatted}</h1>
      <p className="archive-copy">Review the live feed snapshot for this day.</p>

      <div className="archive-grid">
        {items.map((item) => (
          <ContentCard
            key={item.id}
            bookmarked={item.bookmarked}
            meta={item.meta}
            source={item.source}
            summary={item.summary}
            tags={item.tags}
            timestamp={item.timestamp}
            title={item.title}
            url={item.url}
          />
        ))}
      </div>
    </main>
  );
}
