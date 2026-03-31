import React from "react";

type ArchivePageProps = {
  params: {
    date: string;
  };
};

export default function ArchivePage({ params }: ArchivePageProps) {
  return (
    <main className="archive-shell">
      <p className="eyebrow">Archive</p>
      <h1>{params.date}</h1>
      <p className="archive-copy">Review the feed snapshot for this day.</p>
    </main>
  );
}
