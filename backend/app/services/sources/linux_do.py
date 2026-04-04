from __future__ import annotations

from app.core.config import Settings, get_settings
from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import parse_rss_items, safe_fetch_text


DEFAULT_LINUX_DO_RSS_URL = "https://linux.do/tag/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD.rss"
DEFAULT_LINUX_DO_FALLBACKS = (
    "https://linux.do/tag/ai.rss",
    "https://linux.do/latest.rss",
    "https://linux.do/posts.rss",
)
AI_KEYWORDS = (
    "ai",
    "人工智能",
    "llm",
    "claude",
    "chatgpt",
    "openai",
    "gemini",
    "gpt",
    "cursor",
    "deepseek",
    "copilot",
)


def _resolve_feed_urls(settings: Settings) -> list[str]:
    urls: list[str] = []
    primary = settings.linux_do_rss_url or DEFAULT_LINUX_DO_RSS_URL
    if primary:
        urls.append(primary.strip())

    fallback_string = settings.linux_do_fallback_rss_urls or ",".join(DEFAULT_LINUX_DO_FALLBACKS)
    for raw in fallback_string.split(","):
        url = raw.strip()
        if url and url not in urls:
            urls.append(url)
    return urls


def _looks_ai_related(item: dict) -> bool:
    haystack = f"{item.get('title', '')} {item.get('content', '')}".lower()
    return any(keyword in haystack for keyword in AI_KEYWORDS)


def _filter_and_dedupe(items: list[dict]) -> list[dict]:
    deduped: list[dict] = []
    seen_urls: set[str] = set()
    for item in items:
        url = str(item.get("url", ""))
        if not url or url in seen_urls:
            continue
        if not _looks_ai_related(item):
            continue
        seen_urls.add(url)
        deduped.append(item)
    return deduped


def fetch_linux_do_items(settings: Settings | None = None) -> list[dict]:
    resolved = settings or get_settings()
    for feed_url in _resolve_feed_urls(resolved):
        xml = safe_fetch_text(feed_url, headers={"User-Agent": "Mozilla/5.0 ai-github-pulse"})
        if xml is None:
            continue
        items = parse_rss_items(
            xml,
            source="linux_do",
            section="community",
            source_kind=source_kind_for("linux_do"),
            category="community",
            limit=8,
        )
        filtered = _filter_and_dedupe(items)
        if filtered:
            return filtered[:8]
    return []


class LinuxDoSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="linux_do",
            section="community",
            source_kind=source_kind_for("linux_do"),
            auth_required=False,
            description="Linux.do AI community RSS",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_linux_do_items()
