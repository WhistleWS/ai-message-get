from datetime import UTC, datetime
from typing import Any

from app.services import feed_service
from app.services.llm.provider import SummaryProvider
from app.services.sources.registry import SourceRegistry


def normalize(raw: dict[str, Any]) -> dict[str, Any]:
    published_at = raw.get("published_at", datetime.now(UTC))
    if isinstance(published_at, (int, float)):
        published_at = datetime.fromtimestamp(published_at, tz=UTC).isoformat()
    return {
        "id": raw["id"],
        "title": raw["title"],
        "content": raw["content"],
        "summary": raw.get("summary", raw["content"]),
        "source": raw["source"],
        "category": raw["category"],
        "url": raw["url"],
        "score": raw.get("score", 0),
        "published_at": published_at,
    }


def should_summarize(item: dict[str, Any]) -> bool:
    return item["category"] in {"paper", "repository"}


def persist(item: dict[str, Any]) -> dict[str, Any]:
    # 这里把 normalize 后的数据落到统一 items 表，前端和检索都只读这一层。
    feed_service.upsert_items([item])
    return item


def ingest_item(
    raw: dict[str, Any],
    registry: SourceRegistry,
    provider: SummaryProvider | None = None,
) -> dict[str, Any]:
    # 这里保留 JS 常见的 normalize -> enrich -> persist 流程，后面接数据库时不用推翻接口。
    item = normalize(raw)
    item["access"] = registry.classify(item["source"])
    if should_summarize(item) and provider is not None:
        item["summary"] = provider.summarize(item["title"], item["content"])
    return persist(item)
