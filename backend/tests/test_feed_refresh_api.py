from fastapi.testclient import TestClient


def test_refresh_feed_persists_items_from_sources(
    client: TestClient,
    live_source_payloads: dict[str, list[dict]],
    monkeypatch,
) -> None:
    from app.services.sources import anthropic_blog, arxiv, github, hackernews, huggingface_papers, linux_do, openai_blog, reddit, x

    monkeypatch.setattr(github, "fetch_github_items", lambda: live_source_payloads["github"])
    monkeypatch.setattr(arxiv, "fetch_arxiv_items", lambda: live_source_payloads["arxiv"])
    monkeypatch.setattr(hackernews, "fetch_hackernews_items", lambda: live_source_payloads["hackernews"])
    monkeypatch.setattr(openai_blog, "fetch_openai_blog_items", lambda: [])
    monkeypatch.setattr(anthropic_blog, "fetch_anthropic_blog_items", lambda: [])
    monkeypatch.setattr(huggingface_papers, "fetch_huggingface_papers_items", lambda: [])
    monkeypatch.setattr(linux_do, "fetch_linux_do_items", lambda: [])
    monkeypatch.setattr(reddit, "fetch_reddit_items", lambda: [])
    monkeypatch.setattr(x, "fetch_x_items", lambda: [])

    response = client.post("/api/feed/refresh")

    assert response.status_code == 200
    payload = response.json()
    assert payload["ingested"] == 3
    assert payload["total_items"] == 3

    feed = client.get("/api/feed")
    assert feed.status_code == 200
    items = feed.json()["items"]
    assert [item["id"] for item in items] == ["arxiv-1", "gh-trending-1", "hn-1"]


def test_refresh_status_exposes_last_refresh_and_recent_runs(
    client: TestClient,
    live_source_payloads: dict[str, list[dict]],
    monkeypatch,
) -> None:
    from app.services.sources import anthropic_blog, arxiv, github, hackernews, huggingface_papers, linux_do, openai_blog, reddit, x

    monkeypatch.setattr(github, "fetch_github_items", lambda: live_source_payloads["github"])
    monkeypatch.setattr(arxiv, "fetch_arxiv_items", lambda: live_source_payloads["arxiv"])
    monkeypatch.setattr(hackernews, "fetch_hackernews_items", lambda: live_source_payloads["hackernews"])
    monkeypatch.setattr(openai_blog, "fetch_openai_blog_items", lambda: [])
    monkeypatch.setattr(anthropic_blog, "fetch_anthropic_blog_items", lambda: [])
    monkeypatch.setattr(huggingface_papers, "fetch_huggingface_papers_items", lambda: [])
    monkeypatch.setattr(linux_do, "fetch_linux_do_items", lambda: [])
    monkeypatch.setattr(reddit, "fetch_reddit_items", lambda: [])
    monkeypatch.setattr(x, "fetch_x_items", lambda: [])

    response = client.post("/api/feed/refresh")
    assert response.status_code == 200

    status_response = client.get("/api/feed/status")
    assert status_response.status_code == 200

    payload = status_response.json()
    assert payload["last_refresh_at"] is not None
    assert payload["runs"]
    assert payload["runs"][0]["trigger"] == "manual"
    assert payload["runs"][0]["status"] == "success"
    assert payload["runs"][0]["ingested"] == 3
