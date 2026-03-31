from fastapi import FastAPI

from app.api.routes.archive import router as archive_router
from app.api.routes.bookmarks import router as bookmarks_router
from app.api.routes.feed import router as feed_router
from app.api.routes.search import router as search_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-github-pulse"}


app.include_router(feed_router)
app.include_router(archive_router)
app.include_router(search_router)
app.include_router(bookmarks_router)
