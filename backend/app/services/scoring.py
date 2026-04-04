from __future__ import annotations

import re
from datetime import UTC, datetime
from hashlib import sha1
from html import unescape
from typing import Any


SECTION_LABELS: dict[str, str] = {
    "news": "News",
    "papers": "Papers",
    "github": "GitHub",
    "community": "Community",
}

SOURCE_SECTION_MAP: dict[str, str] = {
    "github": "github",
    "arxiv": "papers",
    "huggingface_papers": "papers",
    "openai_blog": "news",
    "anthropic_blog": "news",
    "hackernews": "community",
    "reddit": "community",
    "x": "community",
    "linux_do": "community",
}

SOURCE_KIND_MAP: dict[str, str] = {
    "github": "official_api",
    "arxiv": "rss_or_public",
    "huggingface_papers": "rss_or_public",
    "openai_blog": "rss_or_public",
    "anthropic_blog": "rss_or_public",
    "hackernews": "official_api",
    "reddit": "rss_or_public",
    "x": "restricted_api",
    "linux_do": "rss_or_public",
}

SOURCE_HEAT_WEIGHT: dict[str, int] = {
    "github": 80,
    "arxiv": 70,
    "huggingface_papers": 72,
    "openai_blog": 86,
    "anthropic_blog": 84,
    "hackernews": 64,
    "reddit": 68,
    "x": 92,
    "linux_do": 66,
}


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "zh"
    return "en" if lang.lower().startswith("en") else "zh"


def section_for(source: str, category: str | None = None) -> str:
    if source in SOURCE_SECTION_MAP:
        return SOURCE_SECTION_MAP[source]
    if category == "paper":
        return "papers"
    if category == "repository":
        return "github"
    if category == "news":
        return "news"
    return "community"


def source_kind_for(source: str) -> str:
    return SOURCE_KIND_MAP.get(source, "unstable_or_restricted")


def _parse_published_at(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value.astimezone(UTC).replace(tzinfo=None) if value.tzinfo is not None else value
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=UTC).replace(tzinfo=None)
    if isinstance(value, str) and value:
        normalized = value.replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(normalized)
        except ValueError:
            return None
        return parsed.astimezone(UTC).replace(tzinfo=None) if parsed.tzinfo is not None else parsed
    return None


def compute_heat_score(item: dict[str, Any]) -> int:
    source = str(item.get("source", ""))
    base = SOURCE_HEAT_WEIGHT.get(source, 50)
    engagement = int(item.get("score", 0) or 0)
    published_at = _parse_published_at(item.get("published_at"))
    age_bonus = 0
    if published_at is not None:
        age_days = max((datetime.now(UTC).replace(tzinfo=None) - published_at).days, 0)
        age_bonus = max(0, 50 - age_days * 4)
    return base + min(engagement, 500) // 5 + age_bonus


def build_dedupe_key(title: str, url: str, source: str) -> str:
    normalized = re.sub(r"\s+", " ", f"{title}|{url}|{source}".strip().lower())
    digest = sha1(unescape(normalized).encode("utf-8")).hexdigest()
    return digest[:24]
