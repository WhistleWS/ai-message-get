from app.schemas.item import ItemSchema
from app.services.feed_service import search_items


def search(
    query: str,
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
    lang: str = "zh",
) -> list[ItemSchema]:
    return search_items(
        query,
        source=source,
        sort=sort,
        bookmarked=bookmarked,
        folder=folder,
        window=window,
        section=section,
        lang=lang,
    )
