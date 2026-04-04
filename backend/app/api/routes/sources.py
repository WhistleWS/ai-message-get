from fastapi import APIRouter

from app.schemas.feed import SourceStatusResponse
from app.services.sources.catalog import source_statuses

router = APIRouter()


@router.get("/api/sources/status", response_model=SourceStatusResponse)
def get_source_status() -> SourceStatusResponse:
    return SourceStatusResponse(sources=source_statuses())
