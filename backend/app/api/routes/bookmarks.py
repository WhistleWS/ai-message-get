from fastapi import APIRouter, HTTPException

from app.schemas.feed import BookmarkResponse
from app.services import bookmark_service

router = APIRouter()


@router.post("/api/bookmarks/{item_id}", response_model=BookmarkResponse)
def bookmark_item(item_id: str, folder: str = "Inbox") -> BookmarkResponse:
    try:
        return bookmark_service.add(item_id, folder)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
