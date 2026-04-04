from __future__ import annotations

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import build_item, safe_fetch_json


def _fetch_json(url: str) -> list | dict | None:
    return safe_fetch_json(url, headers={"User-Agent": "ai-github-pulse"})


def fetch_hackernews_items() -> list[dict]:
    story_ids = _fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")
    if not isinstance(story_ids, list):
        return []

    items: list[dict] = []
    for story_id in story_ids[:8]:
        story = _fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
        if not isinstance(story, dict) or "title" not in story:
            continue
        url = story.get("url") or f"https://news.ycombinator.com/item?id={story.get('id', story_id)}"
        items.append(
            build_item(
                source="hackernews",
                section="community",
                source_kind=source_kind_for("hackernews"),
                item_id=f"hn-{story.get('id', story_id)}",
                title=story["title"],
                content=story.get("text") or story["title"],
                url=url,
                category="news",
                score=int(story.get("score", 0) or 0),
                published_at=story.get("time", 0),
            )
        )
    return items


class HackerNewsSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="hackernews",
            section="community",
            source_kind=source_kind_for("hackernews"),
            auth_required=False,
            description="Hacker News top stories",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_hackernews_items()
