from __future__ import annotations

import re
from html import unescape
from urllib.parse import urljoin

from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import build_item, safe_fetch_text


HUGGINGFACE_PAPERS_URL = "https://huggingface.co/papers"


def _extract_page_date(html: str) -> str | None:
    match = re.search(r'og:url" content="https://huggingface\.co/papers/date/([^"]+)"', html)
    return match.group(1) if match else None


def _extract_paper_items(html: str) -> list[dict]:
    page_date = _extract_page_date(html)
    article_pattern = re.compile(r"(<article[^>]*>.*?</article>)", re.S)
    items: list[dict] = []

    for index, article in enumerate(article_pattern.findall(html)):
        href_match = re.search(r'<h3[^>]*>\s*<a href="(/papers/[^"]+)"[^>]*>(.*?)</a>', article, re.S)
        fallback_href_match = re.search(r'href="(/papers/[^"]+)"', article)
        title_match = re.search(r'&quot;title&quot;:&quot;(.*?)&quot;', article)
        visible_title_match = re.search(r'<h3[^>]*>\s*<a href="/papers/[^"]+"[^>]*>(.*?)</a>', article, re.S)
        summary_match = re.search(r'&quot;summary&quot;:&quot;(.*?)&quot;', article)
        score_match = re.search(r'leading-none">(\d+)</div>', article)
        published_match = re.search(r'&quot;publishedAt&quot;:&quot;([^"]+)&quot;', article)
        submitted_match = re.search(r'&quot;submittedOnDailyAt&quot;:&quot;([^"]+)&quot;', article)

        href = href_match.group(1) if href_match else fallback_href_match.group(1) if fallback_href_match else None
        title_raw = title_match.group(1) if title_match else visible_title_match.group(1) if visible_title_match else None

        if not href or not title_raw:
            continue

        title = re.sub(r"<[^>]+>", " ", unescape(title_raw))
        title = " ".join(title.split())
        summary = unescape(summary_match.group(1)) if summary_match else title
        published_at = submitted_match.group(1) if submitted_match else published_match.group(1) if published_match else page_date
        score = int(score_match.group(1)) if score_match else max(80 - index * 2, 1)

        items.append(
            build_item(
                source="huggingface_papers",
                section="papers",
                source_kind=source_kind_for("huggingface_papers"),
                item_id=f"hf-paper-{href.rsplit('/', maxsplit=1)[-1]}",
                title=title,
                content=summary,
                url=urljoin(HUGGINGFACE_PAPERS_URL, href),
                category="paper",
                score=score,
                published_at=published_at,
            )
        )
        if len(items) >= 8:
            break
    return items


def fetch_huggingface_papers_items() -> list[dict]:
    html = safe_fetch_text(HUGGINGFACE_PAPERS_URL, headers={"User-Agent": "Mozilla/5.0"})
    if html is None:
        return []
    return _extract_paper_items(html)


class HuggingFacePapersSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="huggingface_papers",
            section="papers",
            source_kind=source_kind_for("huggingface_papers"),
            auth_required=False,
            description="Hugging Face Daily Papers",
        )

    def fetch_items(self) -> list[dict]:
        return fetch_huggingface_papers_items()
