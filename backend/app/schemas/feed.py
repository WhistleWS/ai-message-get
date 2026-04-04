from pydantic import BaseModel

from app.schemas.item import ItemSchema


class FeedResponse(BaseModel):
    items: list[ItemSchema]


class FeedSection(BaseModel):
    key: str
    title: str
    count: int
    items: list[ItemSchema]


class FeedSectionsResponse(BaseModel):
    top_signals: list[ItemSchema]
    sections: list[FeedSection]


class BookmarkResponse(BaseModel):
    item_id: str
    folder: str
    bookmarked: bool


class FeedRefreshResponse(BaseModel):
    ingested: int
    total_items: int


class RefreshRunItem(BaseModel):
    trigger: str
    status: str
    ingested: int
    started_at: str
    finished_at: str
    error: str | None = None


class RefreshStatusResponse(BaseModel):
    last_refresh_at: str | None = None
    runs: list[RefreshRunItem]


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


class SourceStatusItem(BaseModel):
    source: str
    section: str
    source_kind: str
    enabled: bool
    auth_required: bool
    last_error: str | None = None


class SourceStatusResponse(BaseModel):
    sources: list[SourceStatusItem]


class DailyDigestResponse(BaseModel):
    digest_date: str
    title: str
    summary: str
    detail_summary: str
    title_en: str
    title_zh: str
    summary_en: str
    summary_zh: str
    highlights: list[str]
    highlights_en: list[str]
    highlights_zh: list[str]
    sources: list[dict[str, str | int]]
    sections: list[dict[str, object]]
    item_count: int
    source_count: int
