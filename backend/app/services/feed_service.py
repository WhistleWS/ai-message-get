from datetime import UTC, date, datetime, timedelta

from sqlalchemy import func, or_, select

from app.core.db import get_session_factory
from app.models.bookmark import Bookmark
from app.models.folder import Folder
from app.models.item import Item
from app.schemas.feed import StatsResponse
from app.schemas.item import ItemSchema
from app.services.scoring import build_dedupe_key, compute_heat_score, section_for
from app.services.sections import project_item, project_items


def _query_items(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
) -> list[Item]:
    session = get_session_factory()()
    try:
        stmt = select(Item)
        if source:
            stmt = stmt.where(Item.source == source)
        if section:
            stmt = stmt.where(Item.section == section)
        if bookmarked or folder:
            stmt = stmt.join(Bookmark, Bookmark.item_id == Item.id)
        if folder:
            stmt = stmt.join(Folder, Folder.id == Bookmark.folder_id).where(
                func.lower(Folder.name) == folder.strip().lower()
            )
        if window == "recent":
            threshold = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1)
            stmt = stmt.where(Item.published_at >= threshold)

        if sort == "popular":
            stmt = stmt.order_by(Item.heat_score.desc(), Item.score.desc(), Item.published_at.desc())
        else:
            stmt = stmt.order_by(Item.published_at.desc(), Item.heat_score.desc(), Item.score.desc())
        return list(session.scalars(stmt).all())
    finally:
        session.close()


def list_items(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
    lang: str = "zh",
) -> list[ItemSchema]:
    return project_items(
        _query_items(
            source=source,
            sort=sort,
            bookmarked=bookmarked,
            folder=folder,
            window=window,
            section=section,
        ),
        lang=lang,
    )


def list_item_records(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
) -> list[Item]:
    return _query_items(
        source=source,
        sort=sort,
        bookmarked=bookmarked,
        folder=folder,
        window=window,
        section=section,
    )


def list_by_date(target_date: str, lang: str = "zh") -> list[ItemSchema]:
    session = get_session_factory()()
    try:
        stmt = select(Item).where(func.date(Item.published_at) == target_date).order_by(Item.published_at.desc())
        return project_items(session.scalars(stmt).all(), lang=lang)
    finally:
        session.close()


def get_item(item_id: str, lang: str = "zh") -> ItemSchema | None:
    session = get_session_factory()()
    try:
        item = session.get(Item, item_id)
        return ItemSchema.model_validate(project_item(item, lang=lang)) if item is not None else None
    finally:
        session.close()


def search_items(
    query: str,
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
    lang: str = "zh",
) -> list[ItemSchema]:
    normalized = query.strip()
    if not normalized:
        return []

    session = get_session_factory()()
    try:
        pattern = f"%{normalized.lower()}%"
        stmt = select(Item).where(
            or_(
                func.lower(Item.title).like(pattern),
                func.lower(Item.summary).like(pattern),
                func.lower(Item.title_en).like(pattern),
                func.lower(Item.title_zh).like(pattern),
                func.lower(Item.summary_en).like(pattern),
                func.lower(Item.summary_zh).like(pattern),
                func.lower(Item.source).like(pattern),
                func.lower(Item.category).like(pattern),
            )
        )
        if source:
            stmt = stmt.where(Item.source == source)
        if section:
            stmt = stmt.where(Item.section == section)
        if bookmarked or folder:
            stmt = stmt.join(Bookmark, Bookmark.item_id == Item.id)
        if folder:
            stmt = stmt.join(Folder, Folder.id == Bookmark.folder_id).where(
                func.lower(Folder.name) == folder.strip().lower()
            )
        if window == "recent":
            threshold = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=1)
            stmt = stmt.where(Item.published_at >= threshold)
        if sort == "popular":
            stmt = stmt.order_by(Item.heat_score.desc(), Item.score.desc(), Item.published_at.desc())
        else:
            stmt = stmt.order_by(Item.published_at.desc(), Item.heat_score.desc(), Item.score.desc())
        return project_items(session.scalars(stmt).all(), lang=lang)
    finally:
        session.close()


def _normalize_published_at(value: object) -> datetime:
    if isinstance(value, str):
        normalized = value.replace("Z", "+00:00")
        value = datetime.fromisoformat(normalized)
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            value = value.astimezone(UTC).replace(tzinfo=None)
        return value
    raise TypeError(f"Unsupported published_at value: {value!r}")


def upsert_items(items: list[dict]) -> int:
    session = get_session_factory()()
    ingested = 0
    try:
        for payload in items:
            source = payload["source"]
            category = payload["category"]
            title = payload.get("title") or payload.get("title_en") or payload.get("title_zh") or ""
            summary = payload.get("summary") or payload.get("summary_zh") or payload.get("summary_en") or ""
            title_en = payload.get("title_en") or title
            title_zh = payload.get("title_zh") or title_en
            summary_en = payload.get("summary_en") or summary
            summary_zh = payload.get("summary_zh") or summary_en
            section = payload.get("section") or section_for(source, category)
            source_kind = payload.get("source_kind") or "rss_or_public"
            published_at = _normalize_published_at(payload["published_at"])
            dedupe_key = payload.get("dedupe_key") or build_dedupe_key(title_zh or title_en or "", payload["url"], source)
            heat_score = int(payload.get("heat_score") or compute_heat_score(payload))

            existing = session.get(Item, payload["id"])
            if existing is None:
                existing = session.scalar(select(Item).where(Item.url == payload["url"]))
            if existing is None:
                existing = session.scalar(select(Item).where(Item.dedupe_key == dedupe_key))

            if existing is None:
                existing = Item(id=payload["id"])
                session.add(existing)

            existing.title = title_zh or title_en or title
            existing.summary = summary_zh or summary_en or summary
            existing.title_en = title_en or existing.title
            existing.title_zh = title_zh or existing.title_en
            existing.summary_en = summary_en or existing.summary
            existing.summary_zh = summary_zh or existing.summary_en
            existing.source = source
            existing.source_kind = source_kind
            existing.category = category
            existing.section = section
            existing.url = payload["url"]
            existing.score = int(payload.get("score", 0) or 0)
            existing.heat_score = heat_score
            existing.dedupe_key = dedupe_key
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
