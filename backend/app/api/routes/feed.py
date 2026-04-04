from fastapi import APIRouter

from app.schemas.feed import FeedRefreshResponse, FeedResponse, StatsResponse
from app.services import feed_service, sync_service

router = APIRouter()


@router.get("/api/feed", response_model=FeedResponse)
def get_feed(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
) -> FeedResponse:
    return FeedResponse(
        items=feed_service.list_items(
            source=source,
            sort=sort,
            bookmarked=bookmarked,
            folder=folder,
            window=window,
        )
    )


@router.post("/api/feed/refresh", response_model=FeedRefreshResponse)
def refresh_feed() -> FeedRefreshResponse:
    return sync_service.refresh_feed()


@router.get("/api/stats", response_model=StatsResponse)
def get_stats() -> StatsResponse:
    return feed_service.get_stats()
