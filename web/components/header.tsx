import React from "react";

import type { UiCopy } from "@/lib/i18n";

type HeaderProps = {
  defaultQuery: string;
  title: string;
  copy: UiCopy;
  onSearch: (query: string) => void;
};

export default function Header({ defaultQuery, title, copy, onSearch }: HeaderProps) {
  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    onSearch(String(formData.get("q") ?? ""));
  }

  return (
    <header className="topbar">
      <div>
        <p className="eyebrow">{copy.subtitle}</p>
        <h1>{title}</h1>
      </div>
      <form className="search-shell" onSubmit={handleSubmit}>
        <span className="search-icon">/</span>
        <input
          aria-label={copy.searchPlaceholder}
          defaultValue={defaultQuery}
          name="q"
          placeholder={copy.searchPlaceholder}
          type="search"
        />
      </form>
    </header>
  );
}
