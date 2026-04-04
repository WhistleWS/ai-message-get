from __future__ import annotations

import re
from html import unescape
from urllib.parse import urljoin

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import build_item, safe_fetch_text


ANTHROPIC_NEWS_URL = "https://www.anthropic.com/news"


def _extract_anthropic_items(html: str) -> list[dict]:
    pattern = re.compile(
        r'<a href="(?P<href>/(?:news/[^"]+|[^"]+))"[^>]*>'
        r'.*?(?:<h2[^>]*>(?P<title_h2>.*?)</h2>|<h4[^>]*>(?P<title_h4>.*?)</h4>)'
        r'.*?<p[^>]*>(?P<body>.*?)</p>',
        re.S,
    )
    time_pattern = re.compile(r'<time[^>]*>(?P<date>[^<]+)</time>')

    items: list[dict] = []
    for index, match in enumerate(pattern.finditer(html)):
        title = match.group("title_h2") or match.group("title_h4") or ""
        body = match.group("body") or title
        href = match.group("href")
        block = html[match.start() : match.end() + 1200]
        time_match = time_pattern.search(block)
        published_at = time_match.group("date") if time_match else None
        if not title or not href:
            continue
        items.append(
            build_item(
                source="anthropic_blog",
                section="news",
                source_kind=source_kind_for("anthropic_blog"),
                item_id=f"anthropic-{index}-{href.strip('/').replace('/', '-')}",
                title=unescape(title),
                content=unescape(body),
                url=urljoin(ANTHROPIC_NEWS_URL, href),
                category="news",
                score=max(100 - index * 3, 1),
                published_at=published_at,
            )
        )
        if len(items) >= 8:
            break
    return items


def fetch_anthropic_blog_items() -> list[dict]:
    html = safe_fetch_text(ANTHROPIC_NEWS_URL, headers={"User-Agent": "Mozilla/5.0"})
    if html is None:
        return []
    return _extract_anthropic_items(html)


class AnthropicBlogSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="anthropic_blog",
            section="news",
            source_kind=source_kind_for("anthropic_blog"),
            auth_required=False,
            description="Anthropic newsroom",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_anthropic_blog_items()
