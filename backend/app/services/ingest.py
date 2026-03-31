from datetime import UTC, datetime
from typing import Any

from app.services.llm.provider import SummaryProvider
from app.services.sources.registry import SourceRegistry


def normalize(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": raw["id"],
        "title": raw["title"],
        "content": raw["content"],
        "summary": raw.get("summary", raw["content"]),
        "source": raw["source"],
        "category": raw["category"],
        "url": raw["url"],
        "published_at": raw.get("published_at", datetime.now(UTC).isoformat()),
    }


def should_summarize(item: dict[str, Any]) -> bool:
    return item["category"] in {"paper", "repository"}


def persist(item: dict[str, Any]) -> dict[str, Any]:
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
