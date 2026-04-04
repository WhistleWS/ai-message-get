from datetime import UTC, datetime, timedelta
from json import loads
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def fetch_github_items() -> list[dict]:
    since = (datetime.now(UTC) - timedelta(days=14)).date().isoformat()
    query = quote(f"topic:ai pushed:>={since}")
    request = Request(
        f"https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page=10",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "ai-github-pulse"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            payload = loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError):
        return []

    items: list[dict] = []
    for repo in payload.get("items", []):
        items.append(
            {
                "id": f"github-{repo['id']}",
                "title": repo["full_name"],
                "content": repo.get("description") or repo["full_name"],
                "source": "github",
                "category": "repository",
                "url": repo["html_url"],
                "score": repo.get("stargazers_count", 0),
                "published_at": repo.get("pushed_at") or repo.get("updated_at"),
            }
        )
    return items
