from app.schemas.feed import BookmarkResponse
from app.services.feed_service import get_item

_BOOKMARKS: dict[str, str] = {}


def add(item_id: str, folder: str) -> BookmarkResponse:
    item = get_item(item_id)
    if item is None:
        raise ValueError(f"Unknown item: {item_id}")

    _BOOKMARKS[item_id] = folder
    return BookmarkResponse(item_id=item_id, folder=folder, bookmarked=True)
