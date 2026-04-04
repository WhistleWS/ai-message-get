from datetime import UTC, date, datetime, timedelta

from sqlalchemy import func, select

from app.core.db import get_session_factory
from app.models.bookmark import Bookmark
from app.models.folder import Folder
from app.models.item import Item
from app.schemas.feed import StatsResponse
from app.schemas.item import ItemSchema


def _query_items(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
) -> list[Item]:
    session = get_session_factory()()
    try:
        stmt = select(Item)
        if source:
            stmt = stmt.where(Item.source == source)
        if bookmarked or folder:
            stmt = stmt.join(Bookmark, Bookmark.item_id == Item.id)
        if folder:
            stmt = stmt.join(Folder, Folder.id == Bookmark.folder_id).where(
                func.lower(Folder.name) == folder.strip().lower()
            )
        if window == "recent":
            threshold = datetime.now() - timedelta(days=1)
            stmt = stmt.where(Item.published_at >= threshold)

        if sort == "popular":
            stmt = stmt.order_by(Item.score.desc(), Item.published_at.desc())
        else:
            stmt = stmt.order_by(Item.published_at.desc(), Item.score.desc())
        return list(session.scalars(stmt).all())
    finally:
        session.close()


def list_items(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
) -> list[ItemSchema]:
    return [
        ItemSchema.model_validate(item)
        for item in _query_items(
            source=source,
            sort=sort,
            bookmarked=bookmarked,
            folder=folder,
            window=window,
        )
    ]


def list_by_date(target_date: str) -> list[ItemSchema]:
    session = get_session_factory()()
    try:
        stmt = select(Item).where(func.date(Item.published_at) == target_date).order_by(Item.published_at.desc())
        return [ItemSchema.model_validate(item) for item in session.scalars(stmt).all()]
    finally:
        session.close()


def get_item(item_id: str) -> ItemSchema | None:
    session = get_session_factory()()
    try:
        item = session.get(Item, item_id)
        return ItemSchema.model_validate(item) if item is not None else None
    finally:
        session.close()


def search_items(
    query: str,
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
) -> list[ItemSchema]:
    normalized = query.strip()
    if not normalized:
        return []

    session = get_session_factory()()
    try:
        pattern = f"%{normalized.lower()}%"
        stmt = select(Item).where(
            func.lower(Item.title).like(pattern)
            | func.lower(Item.summary).like(pattern)
        )
        if source:
            stmt = stmt.where(Item.source == source)
        if bookmarked or folder:
            stmt = stmt.join(Bookmark, Bookmark.item_id == Item.id)
        if folder:
            stmt = stmt.join(Folder, Folder.id == Bookmark.folder_id).where(
                func.lower(Folder.name) == folder.strip().lower()
            )
        if window == "recent":
            threshold = datetime.now() - timedelta(days=1)
            stmt = stmt.where(Item.published_at >= threshold)
        if sort == "popular":
            stmt = stmt.order_by(Item.score.desc(), Item.published_at.desc())
        else:
            stmt = stmt.order_by(Item.published_at.desc(), Item.score.desc())
        return [ItemSchema.model_validate(item) for item in session.scalars(stmt).all()]
    finally:
        session.close()


def upsert_items(items: list[dict]) -> int:
    session = get_session_factory()()
    ingested = 0
    try:
        for payload in items:
            existing = session.get(Item, payload["id"])
            if existing is None:
                existing = session.scalar(select(Item).where(Item.url == payload["url"]))

            if existing is None:
                existing = Item(id=payload["id"])
                session.add(existing)

            existing.title = payload["title"]
            existing.summary = payload["summary"]
            existing.source = payload["source"]
            existing.category = payload["category"]
            existing.url = payload["url"]
            existing.score = payload.get("score", 0)
            published_at = payload["published_at"]
            if isinstance(published_at, str):
                normalized = published_at.replace("Z", "+00:00")
                published_at = datetime.fromisoformat(normalized)
            if published_at.tzinfo is not None:
                published_at = published_at.astimezone(UTC).replace(tzinfo=None)
            existing.published_at = published_at
            ingested += 1

        session.commit()
        return ingested
    finally:
        session.close()


def has_items() -> bool:
    session = get_session_factory()()
    try:
        return session.scalar(select(func.count()).select_from(Item)) > 0
    finally:
        session.close()


def get_stats() -> StatsResponse:
    session = get_session_factory()()
    try:
        today = date.today().isoformat()
        today_items = session.scalar(select(func.count()).select_from(Item).where(func.date(Item.published_at) == today)) or 0
        total_items = session.scalar(select(func.count()).select_from(Item)) or 0
        bookmarks = session.scalar(select(func.count()).select_from(Bookmark)) or 0
        sources = session.scalar(select(func.count(func.distinct(Item.source)))) or 0
        return StatsResponse(
            today_items=today_items,
            total_items=total_items,
            bookmarks=bookmarks,
            sources=sources,
        )
    finally:
        session.close()
