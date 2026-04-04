from __future__ import annotations

import re
from dataclasses import dataclass

from app.services.llm.provider import SummaryProvider


def _normalize_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip())


def _strip_noise(value: str) -> str:
    normalized = _normalize_whitespace(value)
    normalized = re.sub(r"^(中文摘要：|中文摘要:|English summary:|English summary：)\s*", "", normalized, flags=re.I)
    normalized = re.sub(r"^(Sponsor\s+)?Star\s+[A-Za-z0-9_.-]+\s*/\s*[A-Za-z0-9_.-]+\s*", "", normalized, flags=re.I)
    normalized = normalized.rstrip("…").rstrip(".").strip()
    return normalized


def _is_ascii_heavy(value: str) -> bool:
    if not value:
        return False
    ascii_chars = sum(1 for char in value if ord(char) < 128)
    return ascii_chars / max(len(value), 1) > 0.7


def _build_zh_summary(title: str, content: str, source_kind: str) -> str:
    cleaned = _strip_noise(content) or _strip_noise(title) or title.strip()
    title_text = _normalize_whitespace(title) or cleaned
    if "/" in title_text and source_kind == "official_api":
        return f"中文摘要：GitHub 热榜项目 {title_text}，核心内容是 {cleaned}。"
    if _is_ascii_heavy(cleaned):
        return f"中文摘要：这条更新围绕 {title_text} 展开，核心信息是 {cleaned}。"
    terminal = "" if cleaned.endswith(("。", "！", "？")) else "。"
    return f"中文摘要：{cleaned}{terminal}"


def _build_en_summary(title: str, content: str) -> str:
    cleaned = _strip_noise(content) or _strip_noise(title) or title.strip()
    terminal = "" if cleaned.endswith((".", "!", "?")) else "."
    return f"English summary: {cleaned}{terminal}"


def summarize_bilingual_text(title: str, content: str, source_kind: str = "news") -> dict[str, str]:
    base_text = content.strip() or title.strip()
    title_text = _normalize_whitespace(title) or _strip_noise(base_text)[:96]

    return {
        "title_en": title_text,
        "title_zh": title_text,
        "summary_en": _build_en_summary(title_text, base_text),
        "summary_zh": _build_zh_summary(title_text, base_text, source_kind=source_kind),
        "source_kind": source_kind,
    }


@dataclass
class LocalBilingualSummaryProvider(SummaryProvider):
    def summarize_bilingual(
        self,
        title: str,
        content: str,
        source_kind: str = "news",
    ) -> dict[str, str]:
        return summarize_bilingual_text(title=title, content=content, source_kind=source_kind)
