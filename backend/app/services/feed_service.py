from datetime import datetime

from app.schemas.item import ItemSchema

_ITEMS: list[ItemSchema] = [
    ItemSchema(
        id="gh-trending-1",
        title="GitHub ranking shifts toward AI tooling",
        summary="A GitHub roundup focused on practical AI developer tooling.",
        source="github",
        category="repository",
        url="https://github.com/example/gh-trending-1",
        score=98,
        published_at=datetime.fromisoformat("2026-03-30T09:00:00"),
    ),
    ItemSchema(
        id="arxiv-1",
        title="Sparse reasoning for efficient models",
        summary="A paper on reducing inference cost while preserving reasoning quality.",
        source="arxiv",
        category="paper",
        url="https://arxiv.org/abs/2603.00001",
        score=92,
        published_at=datetime.fromisoformat("2026-03-30T12:30:00"),
    ),
    ItemSchema(
        id="news-1",
        title="Cloud AI pricing resets competition",
        summary="News summary tracking pricing pressure across model vendors.",
        source="ai_news",
        category="news",
        url="https://example.com/news-1",
        score=75,
        published_at=datetime.fromisoformat("2026-03-29T15:00:00"),
    ),
]


def list_items(source: str | None = None, sort: str = "newest") -> list[ItemSchema]:
    items = _ITEMS
    if source:
        items = [item for item in items if item.source == source]

    if sort == "popular":
        return sorted(items, key=lambda item: item.score, reverse=True)
    return sorted(items, key=lambda item: item.published_at, reverse=True)


def list_by_date(date: str) -> list[ItemSchema]:
    return [item for item in _ITEMS if item.published_at.date().isoformat() == date]


def get_item(item_id: str) -> ItemSchema | None:
    return next((item for item in _ITEMS if item.id == item_id), None)
