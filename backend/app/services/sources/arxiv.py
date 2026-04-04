from __future__ import annotations

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import parse_rss_items, safe_fetch_text


ARXIV_URL = (
    "https://export.arxiv.org/api/query?search_query=cat:cs.AI+OR+cat:cs.LG+OR+cat:cs.CL"
    "&sortBy=lastUpdatedDate&sortOrder=descending&max_results=8"
)


def fetch_arxiv_items() -> list[dict]:
    xml = safe_fetch_text(ARXIV_URL, headers={"User-Agent": "ai-github-pulse"})
    if xml is None:
        return []
    return parse_rss_items(
        xml,
        source="arxiv",
        section="papers",
        source_kind=source_kind_for("arxiv"),
        category="paper",
    )


class ArxivSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="arxiv",
            section="papers",
            source_kind=source_kind_for("arxiv"),
            auth_required=False,
            description="arXiv cs.AI / cs.LG / cs.CL",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_arxiv_items()
