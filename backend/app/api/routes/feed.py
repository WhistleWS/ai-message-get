from fastapi import APIRouter

from app.schemas.feed import FeedResponse
from app.services import feed_service

router = APIRouter()


@router.get("/api/feed", response_model=FeedResponse)
def get_feed(source: str | None = None, sort: str = "newest") -> FeedResponse:
    return FeedResponse(items=feed_service.list_items(source=source, sort=sort))
