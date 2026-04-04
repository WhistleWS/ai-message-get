from fastapi import APIRouter

from app.schemas.feed import DailyDigestResponse, FeedRefreshResponse, FeedResponse, FeedSectionsResponse, RefreshStatusResponse, StatsResponse
from app.services import digest_service, feed_service, sync_service
from app.services.sections import build_sections_response

router = APIRouter()


@router.get("/api/feed", response_model=FeedResponse)
def get_feed(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
    lang: str = "zh",
) -> FeedResponse:
    return FeedResponse(
        items=feed_service.list_items(
            source=source,
            sort=sort,
            bookmarked=bookmarked,
            folder=folder,
            window=window,
            section=section,
            lang=lang,
        )
    )


@router.get("/api/feed/sections", response_model=FeedSectionsResponse)
def get_feed_sections(
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
    section: str | None = None,
    lang: str = "zh",
) -> FeedSectionsResponse:
    items = feed_service.list_item_records(
        source=source,
        sort=sort,
        bookmarked=bookmarked,
        folder=folder,
        window=window,
        section=section,
    )
    return build_sections_response(items, lang=lang)


@router.post("/api/feed/refresh", response_model=FeedRefreshResponse)
def refresh_feed() -> FeedRefreshResponse:
    return sync_service.refresh_feed(trigger="manual")


@router.get("/api/feed/status", response_model=RefreshStatusResponse)
def get_refresh_status() -> RefreshStatusResponse:
    return sync_service.get_refresh_status()


@router.get("/api/digest/today", response_model=DailyDigestResponse | None)
def get_daily_digest(lang: str = "zh") -> DailyDigestResponse | None:
    return digest_service.get_daily_digest(lang=lang)


@router.get("/api/stats", response_model=StatsResponse)
def get_stats() -> StatsResponse:
    return feed_service.get_stats()
