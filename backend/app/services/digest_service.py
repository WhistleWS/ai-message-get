from __future__ import annotations

from collections import Counter
from datetime import UTC, date, datetime
import json
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.core.config import get_settings
from app.core.db import get_session_factory
from app.models.daily_digest import DailyDigest
from app.models.item import Item
from app.schemas.feed import DailyDigestResponse
from app.services.sections import SECTION_TITLES, project_item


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


SOURCE_LABELS = {
    "github": {"en": "GitHub Trending", "zh": "GitHub 热榜"},
    "arxiv": {"en": "ArXiv Papers", "zh": "ArXiv 论文"},
    "hackernews": {"en": "Hacker News", "zh": "黑客新闻"},
    "reddit": {"en": "Reddit", "zh": "Reddit"},
    "linux_do": {"en": "Linux.do", "zh": "Linux.do"},
    "linuxdo": {"en": "Linux.do", "zh": "Linux.do"},
    "openai_blog": {"en": "OpenAI Blog", "zh": "OpenAI 博客"},
    "anthropic_blog": {"en": "Anthropic Blog", "zh": "Anthropic 博客"},
    "huggingface_papers": {"en": "Hugging Face", "zh": "Hugging Face"},
    "x": {"en": "X / Twitter", "zh": "X / Twitter"},
}

DIGEST_SECTION_ORDER = ["community", "github", "news", "papers"]
DIGEST_SECTION_ITEM_LIMITS = {
    "community": 6,
    "github": 4,
    "news": 5,
    "papers": 3,
}


def _source_label(source: str, lang: str) -> str:
    labels = SOURCE_LABELS.get(source, {"en": source.replace("_", " ").title(), "zh": source.replace("_", " ").title()})
    return labels["en" if lang == "en" else "zh"]


def _normalize_digest_text(value: str) -> str:
    return " ".join(value.strip().split())


def _strip_summary_prefix(value: str) -> str:
    normalized = _normalize_digest_text(value)
    for prefix in ("中文摘要：", "中文摘要:", "English summary:", "English summary："):
        if normalized.startswith(prefix):
            return normalized[len(prefix) :].strip()
    return normalized


def _compact_digest_text(value: str, lang: str, limit: int) -> str:
    normalized = _strip_summary_prefix(value)
    if len(normalized) <= limit:
        return normalized

    punctuation = "。！？；.!?;"
    normalized_for_split = normalized.replace("；", "。").replace(";", ".")
    clauses = [part.strip() for part in normalized_for_split.replace("?", ".").replace("!", ".").split("。") if part.strip()]
    assembled = ""
    for clause in clauses:
        candidate = f"{assembled}。{clause}" if assembled and lang == "zh" else f"{assembled}. {clause}" if assembled else clause
        if len(candidate) > limit:
            break
        assembled = candidate
    if assembled:
        terminal = "。" if lang == "zh" else "."
        if assembled.endswith(tuple(punctuation)):
            return assembled[:limit]
        if len(assembled) >= limit:
            return assembled[:limit]
        return f"{assembled[: limit - 1]}{terminal}"

    separators = "，、, "
    clipped = normalized[: limit - 1].rstrip(separators).strip()
    if not clipped:
        clipped = normalized[: limit - 1].strip()
    terminal = "。" if lang == "zh" else "."
    return clipped if clipped.endswith(tuple(punctuation)) else f"{clipped}{terminal}"


def _build_digest_item_summary(title: str, summary: str, content: str, lang: str, source: str = "") -> str:
    base = summary or content or title
    cleaned = _strip_summary_prefix(base)
    if source == "github" and ("…" in base or "..." in base or cleaned.lower().startswith("sponsor star")):
        if lang == "en":
            return f"GitHub trending project {title}. Open the repository page for the full project description and current momentum."
        return f"GitHub 热榜项目 {title}，建议继续查看仓库主页以获取完整介绍和当前热度变化。"
    limit = 96 if lang == "en" else 240
    return _compact_digest_text(base, lang=lang, limit=limit)


def _build_detail_summary(items: list[Item], lang: str) -> str:
    sections = Counter(item.section for item in items)
    sources = Counter(item.source for item in items)
    top_titles = [project_item(item, lang=lang)["title"] for item in items[:3]]
    if lang == "en":
        return (
            f"Today moved through {len(sections)} active lanes and {len(sources)} live sources. "
            f"The strongest themes came from {', '.join(name for name, _ in sections.most_common(2)) or 'mixed coverage'}, "
            f"with standout items including {', '.join(top_titles) or 'the latest AI signals'}."
        )
    return (
        f"今天的新增内容覆盖了 {len(sections)} 个主要分区、{len(sources)} 个活跃来源。"
        f"最突出的方向集中在 {'、'.join(name for name, _ in sections.most_common(2)) or '混合内容'}，"
        f"代表性条目包括 {'、'.join(top_titles) or '今天的 AI 新信号'}。"
    )


def _build_source_breakdown(items: list[Item], lang: str) -> list[dict[str, str | int]]:
    counts = Counter(item.source for item in items)
    return [
        {"key": source, "label": _source_label(source, lang), "count": count}
        for source, count in counts.most_common()
    ]


def _section_title(section: str, lang: str) -> str:
    titles = SECTION_TITLES.get(section, {"en": section.title(), "zh": section.title()})
    return titles["en" if lang == "en" else "zh"]


def _build_section_breakdown(items: list[Item], lang: str) -> list[dict[str, object]]:
    buckets: dict[str, list[Item]] = {}
    for item in items:
        buckets.setdefault(item.section, []).append(item)

    sections: list[dict[str, object]] = []
    for key in DIGEST_SECTION_ORDER:
        bucket = buckets.get(key, [])
        if not bucket:
            continue

        top_sources = Counter(item.source for item in bucket).most_common(2)
        if lang == "en":
            summary = (
                f"{_section_title(key, lang)} contributed {len(bucket)} items, led by "
                f"{', '.join(_source_label(source, lang) for source, _ in top_sources) or 'today’s main feeds'}."
            )
        else:
            summary = (
                f"{_section_title(key, lang)} 分区共纳入 {len(bucket)} 条内容，重点来自 "
                f"{'、'.join(_source_label(source, lang) for source, _ in top_sources) or '今日主要来源'}。"
            )

        section_items = []
        for item in bucket[: DIGEST_SECTION_ITEM_LIMITS.get(key, 6)]:
            projected = project_item(item, lang=lang)
            section_items.append(
                {
                    "id": projected["id"],
                    "title": projected["title"],
                    "summary": _build_digest_item_summary(
                        title=str(projected["title"]),
                        summary=str(projected["summary"]),
                        content="",
                        lang=lang,
                        source=str(projected["source"]),
                    ),
                    "source": projected["source"],
                    "source_label": _source_label(str(projected["source"]), lang),
                    "url": projected["url"],
                    "published_at": projected["published_at"].isoformat(),
                }
            )

        sections.append(
            {
                "key": key,
                "title": _section_title(key, lang),
                "summary": summary,
                "count": len(bucket),
                "items": section_items,
            }
        )

    return sections


def _load_digest_items(digest: DailyDigest) -> list[Item]:
    raw_ids = json.loads(digest.item_ids or "[]")
    item_ids = [item_id for item_id in raw_ids if isinstance(item_id, str)]
    if not item_ids:
        return []

    session = get_session_factory()()
    try:
        rows = session.scalars(select(Item).where(Item.id.in_(item_ids))).all()
        row_map = {row.id: row for row in rows}
        return [row_map[item_id] for item_id in item_ids if item_id in row_map]
    finally:
        session.close()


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
        digest.item_ids = json.dumps([str(_get_value(item, "id", "")) for item in items if _get_value(item, "id", "")])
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
    use_en = lang == "en"
    session = get_session_factory()()
    try:
        digest = session.get(DailyDigest, resolved_date)
    finally:
        session.close()

    if digest is None:
        return None

    items = _load_digest_items(digest)
    return DailyDigestResponse(
        digest_date=resolved_date.isoformat(),
        title=digest.title_en if use_en else digest.title_zh,
        summary=digest.summary_en if use_en else digest.summary_zh,
        detail_summary=_build_detail_summary(items, lang),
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
        sources=_build_source_breakdown(items, lang),
        sections=_build_section_breakdown(items, lang),
        item_count=digest.item_count,
        source_count=digest.source_count,
    )
