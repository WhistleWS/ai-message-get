from fastapi import APIRouter

from app.schemas.feed import FeedResponse
from app.services import search_service

router = APIRouter()


@router.get("/api/search", response_model=FeedResponse)
def search(
    q: str,
    source: str | None = None,
    sort: str = "newest",
    bookmarked: bool = False,
    folder: str | None = None,
    window: str | None = None,
) -> FeedResponse:
    return FeedResponse(
        items=search_service.search(
            q,
            source=source,
            sort=sort,
            bookmarked=bookmarked,
            folder=folder,
            window=window,
        )
    )
