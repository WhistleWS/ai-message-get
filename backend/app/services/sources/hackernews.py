from json import loads
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def _fetch_json(url: str) -> list | dict | None:
    try:
        with urlopen(url, timeout=15) as response:
            return loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError):
        return None


def fetch_hackernews_items() -> list[dict]:
    story_ids = _fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")
    if not isinstance(story_ids, list):
        return []

    items: list[dict] = []
    for story_id in story_ids[:8]:
        story = _fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
        if not isinstance(story, dict) or "title" not in story or "url" not in story:
            continue
        items.append(
            {
                "id": f"hn-{story['id']}",
                "title": story["title"],
                "content": story.get("text") or story["title"],
                "source": "hackernews",
                "category": "news",
                "url": story["url"],
                "score": story.get("score", 0),
                "published_at": story.get("time", 0),
            }
        )
    return items
