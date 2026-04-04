from __future__ import annotations

from datetime import UTC, datetime
from hashlib import sha1
from email.utils import parsedate_to_datetime
from html import unescape
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree


ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _normalize_text(value: str) -> str:
    stripped = re.sub(r"<[^>]+>", " ", unescape(value))
    return " ".join(stripped.split())


def _parse_datetime(value: str | int | float | None) -> str:
    if value is None:
        return datetime.now(UTC).replace(tzinfo=None).isoformat()
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=UTC).replace(tzinfo=None).isoformat()
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError):
            for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d"):
                try:
                    parsed = datetime.strptime(value, fmt)
                except ValueError:
                    continue
                else:
                    break
            else:
                return datetime.now(UTC).replace(tzinfo=None).isoformat()
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(UTC).replace(tzinfo=None)
    return parsed.isoformat()


def safe_fetch_text(url: str, headers: dict[str, str] | None = None, timeout: int = 15) -> str | None:
    request = Request(url, headers=headers or {"User-Agent": "ai-github-pulse"})
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8", errors="replace")
    except (HTTPError, URLError, TimeoutError):
        return None


def safe_fetch_json(url: str, headers: dict[str, str] | None = None, timeout: int = 15) -> Any | None:
    payload = safe_fetch_text(url, headers=headers, timeout=timeout)
    if payload is None:
        return None
    import json

    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        return None


def build_item(
    *,
    source: str,
    section: str,
    source_kind: str,
    item_id: str,
    title: str,
    content: str,
    url: str,
    category: str,
    score: int = 0,
    published_at: str | int | float | None = None,
) -> dict[str, Any]:
    return {
        "id": item_id,
        "title": _normalize_text(title),
        "content": _normalize_text(content or title),
        "source": source,
        "section": section,
        "source_kind": source_kind,
        "category": category,
        "url": url,
        "score": score,
        "published_at": _parse_datetime(published_at),
    }


def parse_rss_items(
    xml: str,
    *,
    source: str,
    section: str,
    source_kind: str,
    category: str = "news",
    limit: int = 8,
) -> list[dict[str, Any]]:
    root = ElementTree.fromstring(xml)
    items: list[dict[str, Any]] = []

    rss_items = root.findall("./channel/item")
    if rss_items:
        for index, entry in enumerate(rss_items[:limit]):
            title = entry.findtext("title", default="")
            url = entry.findtext("link", default="")
            summary = entry.findtext("description", default="")
            published_at = entry.findtext("pubDate", default=None)
            if not title or not url:
                continue
            items.append(
                build_item(
                    source=source,
                    section=section,
                    source_kind=source_kind,
                    item_id=f"{source}-{index}-{sha1(url.encode('utf-8')).hexdigest()[:10]}",
                    title=title,
                    content=summary or title,
                    url=url,
                    category=category,
                    score=max(limit - index, 1),
                    published_at=published_at,
                )
            )
        return items

    for index, entry in enumerate(root.findall("atom:entry", ATOM_NS)[:limit]):
        item_id = entry.findtext("atom:id", default="", namespaces=ATOM_NS)
        title = entry.findtext("atom:title", default="", namespaces=ATOM_NS)
        summary = entry.findtext("atom:summary", default="", namespaces=ATOM_NS)
        published_at = entry.findtext("atom:updated", default="", namespaces=ATOM_NS)
        link = entry.findtext("atom:link", default="", namespaces=ATOM_NS)
        if not link:
            link_element = entry.find("atom:link", ATOM_NS)
            link = link_element.attrib.get("href", "") if link_element is not None else ""
        if not item_id or not title:
            continue
        items.append(
            build_item(
                source=source,
                section=section,
                source_kind=source_kind,
                item_id=item_id.rsplit("/", maxsplit=1)[-1],
                title=title,
                content=summary or title,
                url=link or item_id,
                category=category,
                score=max(limit - index, 1),
                published_at=published_at,
            )
        )
    return items


def parse_reddit_items(
    payload: dict[str, Any],
    *,
    source: str,
    section: str,
    source_kind: str,
    category: str = "community",
    limit: int = 8,
) -> list[dict[str, Any]]:
    children = payload.get("data", {}).get("children", [])
    items: list[dict[str, Any]] = []
    for index, child in enumerate(children[:limit]):
        data = child.get("data", {})
        title = data.get("title")
        url = data.get("url") or data.get("permalink")
        if not title or not url:
            continue
        item_id = data.get("id") or f"{source}-{index}"
        if isinstance(url, str) and url.startswith("/"):
            url = f"https://www.reddit.com{url}"
        items.append(
            build_item(
                source=source,
                section=section,
                source_kind=source_kind,
                item_id=f"{source}-{item_id}",
                title=title,
                content=data.get("selftext") or data.get("title") or title,
                url=url,
                category=category,
                score=int(data.get("score", 0) or 0),
                published_at=data.get("created_utc"),
            )
        )
    return items
