from fastapi import APIRouter

from app.schemas.feed import FolderListResponse
from app.services import bookmark_service

router = APIRouter()


@router.get("/api/folders", response_model=FolderListResponse)
def get_folders() -> FolderListResponse:
    return FolderListResponse(folders=bookmark_service.list_folders())
