from app.core.config import get_settings
from app.services.sources.catalog import list_source_adapters
from app.services.sources.github import _extract_trending_items, fetch_github_items
from app.services.sources.huggingface_papers import _extract_paper_items, fetch_huggingface_papers_items
from app.services.sources.reddit import fetch_reddit_items
from app.services.sources.common import parse_reddit_items, parse_rss_items
from app.services.sources.x import XSourceAdapter


def test_rss_parser_extracts_minimal_items() -> None:
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <item>
          <title>OpenAI release</title>
          <link>https://example.com/openai</link>
          <description>Useful update</description>
          <pubDate>Tue, 01 Apr 2026 10:00:00 GMT</pubDate>
        </item>
      </channel>
    </rss>
    """

    items = parse_rss_items(
        xml,
        source="openai_blog",
        section="news",
        source_kind="rss_or_public",
    )

    assert items[0]["source"] == "openai_blog"
    assert items[0]["section"] == "news"
    assert items[0]["url"] == "https://example.com/openai"


def test_reddit_parser_extracts_hot_items() -> None:
    payload = {
        "data": {
            "children": [
                {
                    "data": {
                        "id": "abc123",
                        "title": "Local LLMs are getting practical",
                        "selftext": "A long post body",
                        "url": "https://reddit.com/r/LocalLLaMA/comments/abc123",
                        "score": 250,
                        "created_utc": 1775000000,
                    }
                }
            ]
        }
    }

    items = parse_reddit_items(
        payload,
        source="reddit",
        section="community",
        source_kind="rss_or_public",
    )

    assert items[0]["id"] == "reddit-abc123"
    assert items[0]["source"] == "reddit"
    assert items[0]["score"] == 250


def test_huggingface_parser_extracts_visible_card_content() -> None:
    html = """
    <meta property="og:url" content="https://huggingface.co/papers/date/2026-04-03" />
    <article class="relative flex flex-col overflow-hidden rounded-xl border">
      <a href="/papers/2603.26164" class="shadow-alternate-sm peer relative block h-56 w-full"></a>
      <div class="leading-none">144</div>
      <h3 class="mb-1 text-lg/6 font-semibold">
        <a href="/papers/2603.26164" class="line-clamp-3">DataFlex: A Unified Framework for Data-Centric Dynamic Training of Large Language Models</a>
      </h3>
      <span>&quot;summary&quot;:&quot;A dynamic training framework for LLMs.&quot;</span>
      <span>&quot;submittedOnDailyAt&quot;:&quot;2026-04-03T01:15:54.414Z&quot;</span>
    </article>
    """

    items = _extract_paper_items(html)

    assert len(items) == 1
    assert items[0]["url"] == "https://huggingface.co/papers/2603.26164"
    assert items[0]["title"].startswith("DataFlex:")
    assert items[0]["score"] == 144


def test_reddit_fetch_uses_rss_feeds(monkeypatch) -> None:
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>tag:reddit.com,2026:abc123</id>
        <title>LocalLLaMA post</title>
        <updated>2026-04-04T08:00:00+00:00</updated>
        <link href="https://www.reddit.com/r/LocalLLaMA/comments/abc123/example/" />
        <summary>body</summary>
      </entry>
    </feed>
    """
    monkeypatch.setattr("app.services.sources.reddit.safe_fetch_text", lambda *args, **kwargs: xml)

    items = fetch_reddit_items()

    assert len(items) >= 1
    assert items[0]["source"] == "reddit"
    assert items[0]["url"].startswith("https://www.reddit.com/r/LocalLLaMA/comments/")


def test_github_trending_parser_extracts_ai_repositories() -> None:
    html = """
    <article class="Box-row">
      <h2 class="h3 lh-condensed">
        <a href="/example/agent-starter">
          example / agent-starter
        </a>
      </h2>
      <p class="col-9 color-fg-muted my-1 pr-4">
        AI agent starter kit for local workflows.
      </p>
      <span>1,234 stars today</span>
    </article>
    <article class="Box-row">
      <h2 class="h3 lh-condensed">
        <a href="/example/css-only">
          example / css-only
        </a>
      </h2>
      <p class="col-9 color-fg-muted my-1 pr-4">
        A generic CSS playground.
      </p>
      <span>999 stars today</span>
    </article>
    """

    items = _extract_trending_items(html)

    assert len(items) == 1
    assert items[0]["source"] == "github"
    assert items[0]["url"] == "https://github.com/example/agent-starter"
    assert items[0]["score"] == 1234


def test_github_trending_parser_ignores_sponsor_meta_when_description_is_missing() -> None:
    html = """
    <article class="Box-row">
      <h2 class="h3 lh-condensed">
        <a href="/example/oh-my-codex">
          example / oh-my-codex
        </a>
      </h2>
      <div> Sponsor Star example / oh-my-codex </div>
      <span>321 stars today</span>
    </article>
    """

    items = _extract_trending_items(html)

    assert len(items) == 1
    assert items[0]["title"] == "example/oh-my-codex"
    assert items[0]["content"] == "example/oh-my-codex"


def test_github_fetch_falls_back_to_recent_search_when_trending_is_thin(monkeypatch) -> None:
    monkeypatch.setattr("app.services.sources.github.safe_fetch_text", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        "app.services.sources.github.safe_fetch_json",
        lambda *args, **kwargs: {
            "items": [
                {
                    "id": 42,
                    "full_name": "example/ai-launch",
                    "html_url": "https://github.com/example/ai-launch",
                    "description": "New AI launch repo",
                    "stargazers_count": 321,
                    "created_at": "2026-04-04T08:00:00Z",
                }
            ]
        },
    )

    items = fetch_github_items()

    assert len(items) == 1
    assert items[0]["id"] == "github-42"
    assert items[0]["published_at"].startswith("2026-04-04T08:00:00")


def test_x_adapter_requires_token_when_unconfigured() -> None:
    adapter = XSourceAdapter()

    assert adapter.is_enabled(get_settings()) is False


def test_x_fetch_uses_keyword_and_signal_account_queries(monkeypatch) -> None:
    from app.core.config import Settings
    from app.services.sources.x import fetch_x_items

    calls: list[str] = []

    def fake_fetch_json(url: str, headers=None, timeout=15):
        calls.append(url)
        if "from%3Aopenai" in url:
            return {
                "data": [
                    {
                        "id": "2",
                        "text": "Signal account tweet",
                        "author_id": "b",
                        "created_at": "2026-04-04T09:00:00Z",
                        "public_metrics": {"like_count": 2, "repost_count": 1},
                    },
                    {
                        "id": "3",
                        "text": "Signal account tweet only",
                        "author_id": "b",
                        "created_at": "2026-04-04T09:05:00Z",
                        "public_metrics": {"like_count": 5, "repost_count": 4},
                    },
                ],
                "includes": {"users": [{"id": "b", "username": "openai"}]},
            }
        return {
            "data": [
                {
                    "id": "1",
                    "text": "Keyword tweet",
                    "author_id": "a",
                    "created_at": "2026-04-04T08:00:00Z",
                    "public_metrics": {"like_count": 10, "repost_count": 2},
                },
                {
                    "id": "2",
                    "text": "Duplicate tweet",
                    "author_id": "a",
                    "created_at": "2026-04-04T08:05:00Z",
                    "public_metrics": {"like_count": 7, "repost_count": 1},
                },
            ],
            "includes": {"users": [{"id": "a", "username": "signal"}]},
        }

    monkeypatch.setattr("app.services.sources.x.safe_fetch_json", fake_fetch_json)

    items = fetch_x_items(
        Settings(
            APP_ENV="test",
            DATABASE_URL="sqlite:///./pulse-test.db",
            X_BEARER_TOKEN="token",
            X_QUERY="LLM",
            X_SIGNAL_ACCOUNTS="openai,anthropic",
        )
    )

    assert len(calls) == 2
    assert any("query=LLM" in call for call in calls)
    assert any("from%3Aopenai" in call for call in calls)
    assert any("from%3Aanthropic" in call for call in calls)
    assert [item["id"] for item in items] == ["x-1", "x-2", "x-3"]


def test_linux_do_fetch_uses_rss_fallback(monkeypatch) -> None:
    from app.core.config import Settings
    from app.services.sources.linux_do import fetch_linux_do_items

    calls: list[str] = []
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <item>
          <title>Linux.do AI roundup</title>
          <link>https://linux.do/t/topic/1</link>
          <description>Discussion roundup</description>
          <pubDate>Sat, 04 Apr 2026 01:00:00 GMT</pubDate>
        </item>
      </channel>
    </rss>
    """

    def fake_fetch_text(url: str, headers=None, timeout=15):
        calls.append(url)
        if url.endswith("latest.rss"):
            return None
        return xml

    monkeypatch.setattr("app.services.sources.linux_do.safe_fetch_text", fake_fetch_text)

    items = fetch_linux_do_items(
        Settings(
            APP_ENV="test",
            DATABASE_URL="sqlite:///./pulse-test.db",
            LINUX_DO_RSS_URL="https://linux.do/latest.rss",
            LINUX_DO_FALLBACK_RSS_URLS="https://linux.do/posts.rss",
        )
    )

    assert calls[0].endswith("latest.rss")
    assert calls[1].endswith("posts.rss")
    assert len(items) == 1
    assert items[0]["source"] == "linux_do"
    assert items[0]["url"] == "https://linux.do/t/topic/1"


def test_source_catalog_includes_new_adapters() -> None:
    names = [adapter.source_name for adapter in list_source_adapters()]

    assert "openai_blog" in names
    assert "anthropic_blog" in names
    assert "huggingface_papers" in names
    assert "reddit" in names
    assert "x" in names
    assert "linux_do" in names
