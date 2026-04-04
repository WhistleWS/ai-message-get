from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime
from typing import Any

from app.models.item import Item
from app.schemas.feed import FeedSection, FeedSectionsResponse
from app.schemas.item import ItemSchema
from app.services.scoring import normalize_lang, section_for


SECTION_TITLES = {
    "news": {"en": "News", "zh": "资讯"},
    "papers": {"en": "Papers", "zh": "论文"},
    "github": {"en": "GitHub", "zh": "GitHub"},
    "community": {"en": "Community", "zh": "社区"},
}


def _item_get(item: Item | dict[str, Any], key: str, default: Any = None) -> Any:
    if isinstance(item, dict):
        return item.get(key, default)
    return getattr(item, key, default)


def project_item(item: Item | dict[str, Any], lang: str = "zh") -> dict[str, Any]:
    language = normalize_lang(lang)
    title_en = _item_get(item, "title_en", "") or _item_get(item, "title", "")
    title_zh = _item_get(item, "title_zh", "") or title_en
    summary_en = _item_get(item, "summary_en", "") or _item_get(item, "summary", "")
    summary_zh = _item_get(item, "summary_zh", "") or summary_en
    display_title = title_en if language == "en" else title_zh or title_en
    display_summary = summary_en if language == "en" else summary_zh or summary_en
    published_at = _item_get(item, "published_at")
    source = _item_get(item, "source", "")
    category = _item_get(item, "category", "")
    section = _item_get(item, "section", "") or section_for(str(source), str(category))

    payload = {
        "id": _item_get(item, "id"),
        "title": display_title,
        "summary": display_summary,
        "title_en": title_en,
        "title_zh": title_zh,
        "summary_en": summary_en,
        "summary_zh": summary_zh,
        "source": source,
        "source_kind": _item_get(item, "source_kind", ""),
        "category": category,
        "section": section,
        "url": _item_get(item, "url", ""),
        "score": int(_item_get(item, "score", 0) or 0),
        "heat_score": int(_item_get(item, "heat_score", 0) or 0),
        "dedupe_key": _item_get(item, "dedupe_key", ""),
        "published_at": published_at,
    }
    return payload


def project_items(items: Iterable[Item | dict[str, Any]], lang: str = "zh") -> list[ItemSchema]:
    return [ItemSchema.model_validate(project_item(item, lang=lang)) for item in items]


def _sort_key(item: dict[str, Any]) -> tuple[int, float, int]:
    published_at = item.get("published_at")
    timestamp = published_at.timestamp() if isinstance(published_at, datetime) else 0.0
    return (-int(item["heat_score"]), -timestamp, -int(item["score"]))


def _section_title(section: str, lang: str) -> str:
    titles = SECTION_TITLES.get(section, {})
    if lang == "en":
        return titles.get("en", section.title())
    return titles.get("zh", titles.get("en", section.title()))


def build_sections_response(items: Iterable[Item | dict[str, Any]], lang: str = "zh") -> FeedSectionsResponse:
    projected = [project_item(item, lang=lang) for item in items]
    sorted_items = sorted(projected, key=_sort_key)
    top_signals = sorted_items[:6]

    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in sorted_items:
        groups[str(item["section"])].append(item)

    ordered_sections = ["news", "papers", "github", "community"]
    sections: list[FeedSection] = []
    for key in ordered_sections:
        bucket = groups.get(key, [])
        if not bucket:
            continue
        sections.append(
            FeedSection(
                key=key,
                title=_section_title(key, normalize_lang(lang)),
                count=len(bucket),
                items=project_items(bucket[:6], lang=lang),
            )
        )

    return FeedSectionsResponse(
        top_signals=project_items(top_signals, lang=lang),
        sections=sections,
    )
