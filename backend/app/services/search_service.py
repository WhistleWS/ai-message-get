from app.schemas.item import ItemSchema
from app.services.feed_service import list_items


def search(query: str) -> list[ItemSchema]:
    normalized = query.strip().lower()
    if not normalized:
        return []

    return [
        item
        for item in list_items()
        if normalized in item.title.lower() or normalized in item.summary.lower()
    ]
