from __future__ import annotations

from urllib.parse import quote

from app.core.config import Settings, get_settings
from app.services.scoring import source_kind_for
from app.services.sources.base import SourceAdapterBase
from app.services.sources.common import safe_fetch_json


DEFAULT_X_QUERY = '(ai OR "artificial intelligence" OR LLM OR Claude OR ChatGPT OR Gemini) -is:retweet lang:en'


def _parse_signal_accounts(value: str | None) -> list[str]:
    if not value:
        return []
    accounts: list[str] = []
    for raw_account in value.split(","):
        account = raw_account.strip().lstrip("@")
        if account:
            accounts.append(account)
    return accounts


def _build_x_queries(settings: Settings) -> list[str]:
    base_query = settings.x_query or DEFAULT_X_QUERY
    queries = [base_query]
    signal_accounts = _parse_signal_accounts(settings.x_signal_accounts)
    if signal_accounts:
        account_query = " OR ".join(f"from:{account}" for account in signal_accounts)
        queries.append(f"({account_query}) ({base_query})")
    return queries


def _fetch_recent_search(query: str, token: str) -> dict | None:
    encoded_query = quote(query)
    return safe_fetch_json(
        (
            "https://api.x.com/2/tweets/search/recent"
            f"?query={encoded_query}&max_results=10&tweet.fields=created_at,public_metrics,lang&expansions=author_id"
        ),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "ai-github-pulse"},
    )


def _build_x_item(tweet: dict, author: dict) -> dict | None:
    metrics = tweet.get("public_metrics", {})
    username = author.get("username", "x")
    tweet_id = tweet.get("id")
    if not tweet_id:
        return None
    return {
        "id": f"x-{tweet_id}",
        "title": tweet.get("text", "").split("\n", maxsplit=1)[0][:120],
        "content": tweet.get("text", ""),
        "source": "x",
        "section": "community",
        "source_kind": source_kind_for("x"),
        "category": "community",
        "url": f"https://x.com/{username}/status/{tweet_id}",
        "score": int(metrics.get("like_count", 0) or 0) + int(metrics.get("repost_count", 0) or 0),
        "published_at": tweet.get("created_at"),
    }


def fetch_x_items(settings: Settings | None = None) -> list[dict]:
    resolved = settings or get_settings()
    token = resolved.x_bearer_token
    if not token:
        return []
    items: list[dict] = []
    seen_ids: set[str] = set()
    for query in _build_x_queries(resolved):
        payload = _fetch_recent_search(query, token)
        if not isinstance(payload, dict):
            continue
        data = payload.get("data", [])
        includes = payload.get("includes", {}).get("users", [])
        authors = {user.get("id"): user for user in includes if isinstance(user, dict)}
        for tweet in data[:8]:
            if not isinstance(tweet, dict):
                continue
            tweet_id = tweet.get("id")
            if not tweet_id or tweet_id in seen_ids:
                continue
            author = authors.get(tweet.get("author_id"), {})
            item = _build_x_item(tweet, author)
            if item is None:
                continue
            seen_ids.add(tweet_id)
            items.append(item)
            if len(items) >= 8:
                return items
    return items


class XSourceAdapter(SourceAdapterBase):
    def __init__(self) -> None:
        super().__init__(
            source_name="x",
            section="community",
            source_kind=source_kind_for("x"),
            auth_required=True,
            description="X / Twitter signal search",
        )

    def is_enabled(self, settings: Settings | None = None) -> bool:
        resolved = settings or get_settings()
        return bool(resolved.x_bearer_token)

    def fetch_items(self) -> list[dict]:
        return fetch_x_items()
