from fastapi import APIRouter

from app.schemas.feed import FeedResponse
from app.services import feed_service

router = APIRouter()


@router.get("/api/archive", response_model=FeedResponse)
def get_archive(date: str, lang: str = "zh") -> FeedResponse:
    return FeedResponse(items=feed_service.list_by_date(date, lang=lang))
