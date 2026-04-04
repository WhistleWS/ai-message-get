import React from "react";

type HeaderProps = {
  defaultQuery: string;
  title: string;
  onSearch: (query: string) => void;
};

export default function Header({ defaultQuery, title, onSearch }: HeaderProps) {
  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    onSearch(String(formData.get("q") ?? ""));
  }

  return (
    <header className="topbar">
      <div>
        <p className="eyebrow">Local-first intelligence board</p>
        <h1>{title}</h1>
      </div>
      <form className="search-shell" onSubmit={handleSubmit}>
        <span className="search-icon">/</span>
        <input
          aria-label="Search topics, papers, or repos"
          defaultValue={defaultQuery}
          name="q"
          placeholder="Search topics, papers, or repos..."
          type="search"
        />
      </form>
    </header>
  );
}
