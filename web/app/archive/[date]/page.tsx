import React from "react";

import ContentCard from "@/components/content-card";
import { fetchArchive } from "@/lib/api";
import { getUiCopy } from "@/lib/i18n";
import type { Locale } from "@/lib/types";

type ArchivePageProps = {
  params: Promise<{
    date: string;
  }>;
  searchParams?: Promise<Record<string, string | string[] | undefined>>;
};

function resolveLocale(value?: string): Locale {
  return value === "en" ? "en" : "zh";
}

export default async function ArchivePage({ params, searchParams }: ArchivePageProps) {
  const { date } = await params;
  const resolvedSearchParams = searchParams ? await searchParams : {};
  const locale = resolveLocale(typeof resolvedSearchParams.lang === "string" ? resolvedSearchParams.lang : undefined);
  const ui = getUiCopy(locale);
  const items = await fetchArchive(date, locale).catch(() => []);
  const formatted = date.replace(/-/g, ". ");

  return (
    <main className="archive-shell">
      <p className="eyebrow">{ui.archiveSnapshot}</p>
      <h1>{formatted}</h1>
      <p className="archive-copy">
        {locale === "zh"
          ? "查看这一天的实时信息快照。"
          : "Review the live feed snapshot for this day."}
      </p>

      <div className="archive-grid">
        {items.map((item) => (
          <ContentCard
            bookmarkFolder="Inbox"
            bookmarkFolderOptions={[{ label: ui.inbox, value: "Inbox" }]}
            key={item.id}
            bookmarked={item.bookmarked}
            onBookmarkFolderChange={() => {}}
            item={item}
            locale={locale}
          />
        ))}
      </div>
    </main>
  );
}
