from datetime import UTC, datetime
from typing import Any

from app.services import feed_service
from app.services.llm.bilingual import summarize_bilingual_text
from app.services.llm.provider import SummaryProvider
from app.services.scoring import build_dedupe_key, compute_heat_score, section_for
from app.services.sources.registry import SourceRegistry


def normalize(raw: dict[str, Any]) -> dict[str, Any]:
    published_at = raw.get("published_at", datetime.now(UTC))
    if isinstance(published_at, (int, float)):
        published_at = datetime.fromtimestamp(published_at, tz=UTC).isoformat()
    title = raw["title"]
    content = raw["content"]
    summary = raw.get("summary", content)
    return {
        "id": raw["id"],
        "title": title,
        "content": content,
        "summary": summary,
        "title_en": raw.get("title_en") or title,
        "title_zh": raw.get("title_zh") or title,
        "summary_en": raw.get("summary_en") or summary,
        "summary_zh": raw.get("summary_zh") or summary,
        "source": raw["source"],
        "category": raw["category"],
        "url": raw["url"],
        "score": raw.get("score", 0),
        "published_at": published_at,
        "section": raw.get("section") or section_for(raw["source"], raw["category"]),
    }


def should_summarize(item: dict[str, Any]) -> bool:
    return True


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
    if provider is not None and should_summarize(item):
        bilingual = provider.summarize_bilingual(
            item["title"],
            item["content"],
            source_kind=item["access"],
        )
    else:
        bilingual = summarize_bilingual_text(
            item["title"],
            item["content"],
            source_kind=item["access"],
        )
    item.update(bilingual)
    item["summary"] = item["summary_zh"] or item["summary_en"] or item["summary"]
    item["title"] = item["title_zh"] or item["title_en"] or item["title"]
    item["dedupe_key"] = build_dedupe_key(item["title"], item["url"], item["source"])
    item["heat_score"] = compute_heat_score(item)
    return persist(item)
