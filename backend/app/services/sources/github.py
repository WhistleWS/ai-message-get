from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from html import unescape
from urllib.parse import quote

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import build_item, safe_fetch_json, safe_fetch_text


GITHUB_TRENDING_URL = "https://github.com/trending?since=daily"
AI_KEYWORDS = (
    "ai",
    "agent",
    "agents",
    "codex",
    "llm",
    "gpt",
    "rag",
    "diffusion",
    "model",
    "openai",
    "anthropic",
    "gemini",
    "claude",
    "deepseek",
    "cursor",
    "copilot",
)
AI_KEYWORD_PATTERNS = tuple(
    re.compile(rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])", re.I) for keyword in AI_KEYWORDS
)


def _normalize_text(value: str) -> str:
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", value)).split())


def _is_ai_repo(*parts: str) -> bool:
    haystack = " ".join(parts).lower()
    return any(pattern.search(haystack) for pattern in AI_KEYWORD_PATTERNS)


def _extract_trending_items(html: str) -> list[dict]:
    article_pattern = re.compile(r"(<article[^>]*Box-row[^>]*>.*?</article>)", re.S)
    href_pattern = re.compile(r'<h2[^>]*>.*?<a[^>]*href="(?P<href>/[^"/]+/[^"/?#]+)"[^>]*>(?P<title>.*?)</a>', re.S)
    desc_pattern = re.compile(r'<p[^>]*class="[^"]*color-fg-muted[^"]*"[^>]*>(?P<desc>.*?)</p>', re.S)
    stars_pattern = re.compile(r'(?P<count>[\d,]+)\s+stars\s+today', re.I)
    fallback_stars_pattern = re.compile(r'>(?P<count>[\d,]+)</span>\s*stars\s+today', re.I)

    items: list[dict] = []
    now_iso = datetime.now(UTC).replace(tzinfo=None).isoformat()

    for index, article in enumerate(article_pattern.findall(html)):
        href_match = href_pattern.search(article)
        if href_match is None:
            continue

        repo_path = href_match.group("href")
        repo_name = _normalize_text(href_match.group("title")).replace(" / ", "/")
        description_match = desc_pattern.search(article)
        description = _normalize_text(description_match.group("desc")) if description_match else repo_name
        if not _is_ai_repo(repo_name, description):
            continue

        stars_match = stars_pattern.search(article) or fallback_stars_pattern.search(article)
        today_stars = int((stars_match.group("count") if stars_match else "0").replace(",", ""))

        items.append(
            build_item(
                source="github",
                section="github",
                source_kind=source_kind_for("github"),
                item_id=f"github-trending-{repo_path.strip('/').replace('/', '-')}",
                title=repo_name,
                content=description or repo_name,
                url=f"https://github.com{repo_path}",
                category="repository",
                score=today_stars or max(40 - index * 2, 1),
                published_at=now_iso,
            )
        )
        if len(items) >= 8:
            break

    return items


def _search_recent_ai_repositories() -> list[dict]:
    since = (datetime.now(UTC) - timedelta(days=7)).date().isoformat()
    query = quote(f"topic:ai created:>={since}")
    payload = safe_fetch_json(
        f"https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page=10",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "ai-github-pulse"},
    )
    if not isinstance(payload, dict):
        return []

    items: list[dict] = []
    for index, repo in enumerate(payload.get("items", [])):
        title = repo.get("full_name")
        url = repo.get("html_url")
        if not title or not url:
            continue
        items.append(
            build_item(
                source="github",
                section="github",
                source_kind=source_kind_for("github"),
                item_id=f"github-{repo.get('id', index)}",
                title=title,
                content=repo.get("description") or title,
                url=url,
                category="repository",
                score=int(repo.get("stargazers_count", 0) or 0),
                published_at=repo.get("created_at") or repo.get("updated_at"),
            )
        )
    return items


def fetch_github_items() -> list[dict]:
    html = safe_fetch_text(GITHUB_TRENDING_URL, headers={"User-Agent": "Mozilla/5.0 ai-github-pulse"})
    trending_items = _extract_trending_items(html) if html else []
    if len(trending_items) >= 4:
        return trending_items[:8]

    fallback_items = _search_recent_ai_repositories()
    combined = trending_items + [item for item in fallback_items if item["url"] not in {entry["url"] for entry in trending_items}]
    return combined[:8]


class GitHubSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="github",
            section="github",
            source_kind=source_kind_for("github"),
            auth_required=False,
            description="GitHub Trending AI repositories",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_github_items()
