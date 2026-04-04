from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.archive import router as archive_router
from app.api.routes.bookmarks import router as bookmarks_router
from app.api.routes.feed import router as feed_router
from app.api.routes.folders import router as folders_router
from app.api.routes.search import router as search_router
from app.core.config import get_settings
from app.core.db import init_db
from app.services.sync_service import bootstrap_feed


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    init_db()
    if settings.app_env != "test":
        bootstrap_feed()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "ai-github-pulse"}

    app.include_router(feed_router)
    app.include_router(archive_router)
    app.include_router(search_router)
    app.include_router(bookmarks_router)
    app.include_router(folders_router)
    return app


app = create_app()
