from fastapi.testclient import TestClient


def test_feed_filters_by_source(populated_client: TestClient) -> None:
    response = populated_client.get("/api/feed?source=github")

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert items[0]["id"] == "gh-trending-1"
    assert items[0]["source"] == "github"
    assert "title_zh" in items[0]
    assert "summary_zh" in items[0]


def test_stats_report_real_counts(populated_client: TestClient) -> None:
    populated_client.post("/api/bookmarks/gh-trending-1?folder=LLM")

    response = populated_client.get("/api/stats")

    assert response.status_code == 200
    payload = response.json()
    assert payload["total_items"] == 3
    assert payload["bookmarks"] == 1
    assert payload["sources"] == 3


def test_feed_filters_bookmarks_and_folder(populated_client: TestClient) -> None:
    populated_client.post("/api/bookmarks/gh-trending-1?folder=LLM")

    bookmarks = populated_client.get("/api/feed?bookmarked=true")
    folder = populated_client.get("/api/feed?folder=LLM")

    assert bookmarks.status_code == 200
    assert [item["id"] for item in bookmarks.json()["items"]] == ["gh-trending-1"]
    assert folder.status_code == 200
    assert [item["id"] for item in folder.json()["items"]] == ["gh-trending-1"]


def test_feed_recent_window_only_returns_fresh_items(client: TestClient, monkeypatch) -> None:
    from app.services.sources import anthropic_blog, arxiv, github, hackernews, huggingface_papers, linux_do, openai_blog, reddit, x

    monkeypatch.setattr(
        github,
        "fetch_github_items",
        lambda: [
            {
                "id": "gh-now",
                "title": "Fresh repo",
                "content": "Still hot",
                "source": "github",
                "category": "repository",
                "url": "https://github.com/example/fresh",
                "score": 10,
                "published_at": "2099-01-01T10:00:00",
            }
        ],
    )
    monkeypatch.setattr(
        arxiv,
        "fetch_arxiv_items",
        lambda: [
            {
                "id": "arxiv-old",
                "title": "Old paper",
                "content": "Out of window",
                "source": "arxiv",
                "category": "paper",
                "url": "https://arxiv.org/abs/old",
                "score": 0,
                "published_at": "2020-01-01T10:00:00",
            }
        ],
    )
    monkeypatch.setattr(hackernews, "fetch_hackernews_items", lambda: [])
    monkeypatch.setattr(openai_blog, "fetch_openai_blog_items", lambda: [])
    monkeypatch.setattr(anthropic_blog, "fetch_anthropic_blog_items", lambda: [])
    monkeypatch.setattr(huggingface_papers, "fetch_huggingface_papers_items", lambda: [])
    monkeypatch.setattr(linux_do, "fetch_linux_do_items", lambda: [])
    monkeypatch.setattr(reddit, "fetch_reddit_items", lambda: [])
    monkeypatch.setattr(x, "fetch_x_items", lambda: [])
    client.post("/api/feed/refresh")

    response = client.get("/api/feed?window=recent")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == ["gh-now"]


def test_feed_projects_language_variants(populated_client: TestClient) -> None:
    zh_response = populated_client.get("/api/feed?lang=zh")
    en_response = populated_client.get("/api/feed?lang=en")

    assert zh_response.status_code == 200
    assert en_response.status_code == 200
    zh_item = zh_response.json()["items"][0]
    en_item = en_response.json()["items"][0]

    assert zh_item["summary"].startswith("中文摘要")
    assert en_item["summary"].startswith("English summary")
