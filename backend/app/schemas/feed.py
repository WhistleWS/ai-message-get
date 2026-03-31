from pydantic import BaseModel

from app.schemas.item import ItemSchema


class FeedResponse(BaseModel):
    items: list[ItemSchema]


class BookmarkResponse(BaseModel):
    item_id: str
    folder: str
    bookmarked: bool
