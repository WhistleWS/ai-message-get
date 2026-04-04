from __future__ import annotations

from collections import Counter
from datetime import UTC, date, datetime
from typing import Any
from zoneinfo import ZoneInfo

from app.core.config import get_settings
from app.core.db import get_session_factory
from app.models.daily_digest import DailyDigest
from app.schemas.feed import DailyDigestResponse


def _get_value(item: dict[str, Any], key: str, default: Any = None) -> Any:
    return item.get(key, default)


def _resolve_digest_date(digest_date: date | None = None) -> date:
    if digest_date is not None:
        return digest_date
    settings = get_settings()
    return datetime.now(ZoneInfo(settings.refresh_timezone)).date()


def _pick_highlights(items: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    ranked = sorted(
        items,
        key=lambda item: (
            int(_get_value(item, "heat_score", 0) or 0),
            int(_get_value(item, "score", 0) or 0),
            str(_get_value(item, "published_at", "")),
        ),
        reverse=True,
    )[:3]
    highlights_en = [
        _get_value(item, "title_en") or _get_value(item, "title")
        for item in ranked
        if (_get_value(item, "title_en") or _get_value(item, "title"))
    ]
    highlights_zh = [
        _get_value(item, "title_zh") or _get_value(item, "title")
        for item in ranked
        if (_get_value(item, "title_zh") or _get_value(item, "title"))
    ]
    return highlights_en, highlights_zh


def _build_summary(items: list[dict[str, Any]], digest_date: date) -> dict[str, object]:
    sections = Counter(str(_get_value(item, "section", "unknown")) for item in items)
    sources = Counter(str(_get_value(item, "source", "unknown")) for item in items)
    item_count = len(items)
    source_count = len(sources)
    top_sections = [name for name, _ in sections.most_common(2)]
    section_en = ", ".join(top_sections) if top_sections else "mixed signals"
    section_zh = "、".join(top_sections) if top_sections else "混合信号"
    source_en = ", ".join(source.replace("_", " ") for source, _ in sources.most_common(3))
    source_zh = "、".join(source.replace("_", " ") for source, _ in sources.most_common(3))
    highlights_en, highlights_zh = _pick_highlights(items)

    title_en = f"Daily AI Brief · {digest_date.isoformat()}"
    title_zh = f"每日 AI 摘要 · {digest_date.isoformat()}"
    summary_en = (
        f"Collected {item_count} fresh signals across {source_count} sources. "
        f"Today's flow leans toward {section_en}, led by {source_en or 'core AI feeds'}."
    )
    summary_zh = (
        f"今日共汇总 {item_count} 条新信号，覆盖 {source_count} 个来源。"
        f"整体重心偏向 {section_zh}，重点来源包括 {source_zh or '核心 AI 来源'}。"
    )

    return {
        "title_en": title_en,
        "title_zh": title_zh,
        "summary_en": summary_en,
        "summary_zh": summary_zh,
        "highlights_en": "\n".join(highlights_en),
        "highlights_zh": "\n".join(highlights_zh),
        "item_count": item_count,
        "source_count": source_count,
    }


def regenerate_daily_digest(
    items: list[dict[str, Any]],
    digest_date: date | None = None,
    updated_at: datetime | None = None,
) -> DailyDigest | None:
    if not items:
        return None

    resolved_date = _resolve_digest_date(digest_date)
    session = get_session_factory()()
    try:
        payload = _build_summary(items, resolved_date)
        digest = session.get(DailyDigest, resolved_date)
        if digest is None:
            digest = DailyDigest(
                digest_date=resolved_date,
                updated_at=updated_at or datetime.now(UTC).replace(tzinfo=None),
            )
            session.add(digest)

        digest.title_en = str(payload["title_en"])
        digest.title_zh = str(payload["title_zh"])
        digest.summary_en = str(payload["summary_en"])
        digest.summary_zh = str(payload["summary_zh"])
        digest.highlights_en = str(payload["highlights_en"])
        digest.highlights_zh = str(payload["highlights_zh"])
        digest.item_count = int(payload["item_count"])
        digest.source_count = int(payload["source_count"])
        digest.updated_at = updated_at or datetime.now(UTC).replace(tzinfo=None)
        session.commit()
        session.refresh(digest)
        return digest
    finally:
        session.close()


def get_daily_digest(lang: str = "zh", digest_date: date | None = None) -> DailyDigestResponse | None:
    resolved_date = _resolve_digest_date(digest_date)
    session = get_session_factory()()
    try:
        digest = session.get(DailyDigest, resolved_date)
        if digest is None:
            return None
        use_en = lang == "en"
        return DailyDigestResponse(
            digest_date=resolved_date.isoformat(),
            title=digest.title_en if use_en else digest.title_zh,
            summary=digest.summary_en if use_en else digest.summary_zh,
            title_en=digest.title_en,
            title_zh=digest.title_zh,
            summary_en=digest.summary_en,
            summary_zh=digest.summary_zh,
            highlights=[
                entry
                for entry in (digest.highlights_en if use_en else digest.highlights_zh).splitlines()
                if entry
            ],
            highlights_en=[entry for entry in digest.highlights_en.splitlines() if entry],
            highlights_zh=[entry for entry in digest.highlights_zh.splitlines() if entry],
            item_count=digest.item_count,
            source_count=digest.source_count,
        )
    finally:
        session.close()
