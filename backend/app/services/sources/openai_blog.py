from __future__ import annotations

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import parse_rss_items, safe_fetch_text


OPENAI_RSS_URL = "https://openai.com/news/rss.xml"


def fetch_openai_blog_items() -> list[dict]:
    xml = safe_fetch_text(OPENAI_RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
    if xml is None:
        return []
    return parse_rss_items(
        xml,
        source="openai_blog",
        section="news",
        source_kind=source_kind_for("openai_blog"),
        category="news",
    )


class OpenAIBlogSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="openai_blog",
            section="news",
            source_kind=source_kind_for("openai_blog"),
            auth_required=False,
            description="OpenAI News RSS",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_openai_blog_items()
