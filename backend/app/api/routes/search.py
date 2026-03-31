from fastapi import APIRouter

from app.schemas.feed import FeedResponse
from app.services import search_service

router = APIRouter()


@router.get("/api/search", response_model=FeedResponse)
def search(q: str) -> FeedResponse:
    return FeedResponse(items=search_service.search(q))
