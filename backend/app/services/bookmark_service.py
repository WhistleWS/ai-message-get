import re

from sqlalchemy import select

from app.core.db import get_session_factory
from app.models.bookmark import Bookmark
from app.models.folder import Folder
from sqlalchemy import func

from app.schemas.feed import BookmarkResponse, FolderSummary
from app.services.feed_service import get_item


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "-", value.strip().lower())
    return normalized.strip("-") or "inbox"


def add(item_id: str, folder: str) -> BookmarkResponse:
    item = get_item(item_id)
    if item is None:
        raise ValueError(f"Unknown item: {item_id}")

    session = get_session_factory()()
    try:
        folder_id = _slugify(folder)
        folder_record = session.get(Folder, folder_id)
        if folder_record is None:
            folder_record = Folder(id=folder_id, name=folder)
            session.add(folder_record)

        bookmark = session.scalar(select(Bookmark).where(Bookmark.item_id == item_id))
        if bookmark is None:
            bookmark = Bookmark(id=f"{folder_id}:{item_id}", item_id=item_id, folder_id=folder_id)
            session.add(bookmark)
        else:
            bookmark.folder_id = folder_id

        session.commit()
        return BookmarkResponse(item_id=item_id, folder=folder_record.name, bookmarked=True)
    finally:
        session.close()


def list_folders() -> list[FolderSummary]:
    session = get_session_factory()()
    try:
        stmt = (
            select(Folder, func.count(Bookmark.id))
            .outerjoin(Bookmark, Bookmark.folder_id == Folder.id)
            .group_by(Folder.id)
            .order_by(Folder.name.asc())
        )
        rows = session.execute(stmt).all()
        return [
            FolderSummary(id=folder.id, name=folder.name, count=count)
            for folder, count in rows
        ]
    finally:
        session.close()
