from app.schemas.feed import FeedRefreshResponse
from app.services import feed_service
from app.services.ingest import ingest_item
from app.services.sources import arxiv, github, hackernews
from app.services.sources.registry import SourceRegistry


def collect_live_items() -> list[dict]:
    return [
        *github.fetch_github_items(),
        *arxiv.fetch_arxiv_items(),
        *hackernews.fetch_hackernews_items(),
    ]


def refresh_feed() -> FeedRefreshResponse:
    registry = SourceRegistry()
    ingested = 0

    for raw in collect_live_items():
        ingest_item(raw, registry=registry)
        ingested += 1

    return FeedRefreshResponse(ingested=ingested, total_items=len(feed_service.list_items()))


def bootstrap_feed() -> None:
    if feed_service.has_items():
        return

    try:
        refresh_feed()
    except Exception:
        # 启动时抓取失败不能阻断 API，本地页面仍应能以空态启动。
        return
