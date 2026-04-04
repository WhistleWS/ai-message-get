from __future__ import annotations

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import parse_rss_items, safe_fetch_text


REDDIT_SUBREDDITS = ("LocalLLaMA", "artificial")


def fetch_reddit_items() -> list[dict]:
    items: list[dict] = []
    for subreddit in REDDIT_SUBREDDITS:
        xml = safe_fetch_text(
            f"https://www.reddit.com/r/{subreddit}/.rss",
            headers={"User-Agent": "Mozilla/5.0 ai-github-pulse"},
        )
        if xml is None:
            continue
        items.extend(
            parse_rss_items(
                xml,
                source="reddit",
                section="community",
                source_kind=source_kind_for("reddit"),
                category="community",
                limit=4,
            )
        )
    return items[:8]


class RedditSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="reddit",
            section="community",
            source_kind=source_kind_for("reddit"),
            auth_required=False,
            description="Reddit AI communities",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_reddit_items()
