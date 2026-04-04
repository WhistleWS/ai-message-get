from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree


ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def fetch_arxiv_items() -> list[dict]:
    request = Request(
        "https://export.arxiv.org/api/query?search_query=cat:cs.AI+OR+cat:cs.LG+OR+cat:cs.CL&sortBy=lastUpdatedDate&sortOrder=descending&max_results=8",
        headers={"User-Agent": "ai-github-pulse"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            raw = response.read().decode("utf-8")
    except (HTTPError, URLError, TimeoutError):
        return []

    root = ElementTree.fromstring(raw)
    items: list[dict] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        item_id = entry.findtext("atom:id", default="", namespaces=ATOM_NS)
        title = " ".join((entry.findtext("atom:title", default="", namespaces=ATOM_NS)).split())
        summary = " ".join((entry.findtext("atom:summary", default="", namespaces=ATOM_NS)).split())
        updated = entry.findtext("atom:updated", default="", namespaces=ATOM_NS)
        if not item_id or not title:
            continue
        items.append(
            {
                "id": item_id.rsplit("/", maxsplit=1)[-1],
                "title": title,
                "content": summary,
                "source": "arxiv",
                "category": "paper",
                "url": item_id,
                "score": 0,
                "published_at": updated,
            }
        )
    return items
