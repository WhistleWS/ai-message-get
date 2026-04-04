from pydantic import BaseModel

from app.schemas.item import ItemSchema


class FeedResponse(BaseModel):
    items: list[ItemSchema]


class BookmarkResponse(BaseModel):
    item_id: str
    folder: str
    bookmarked: bool


class FeedRefreshResponse(BaseModel):
    ingested: int
    total_items: int


class StatsResponse(BaseModel):
    today_items: int
    total_items: int
    bookmarks: int
    sources: int


class FolderSummary(BaseModel):
    id: str
    name: str
    count: int


class FolderListResponse(BaseModel):
    folders: list[FolderSummary]
