from fastapi.testclient import TestClient


def test_refresh_feed_persists_items_from_sources(
    client: TestClient,
    live_source_payloads: dict[str, list[dict]],
    monkeypatch,
) -> None:
    from app.services.sources import arxiv, github, hackernews

    monkeypatch.setattr(github, "fetch_github_items", lambda: live_source_payloads["github"])
    monkeypatch.setattr(arxiv, "fetch_arxiv_items", lambda: live_source_payloads["arxiv"])
    monkeypatch.setattr(hackernews, "fetch_hackernews_items", lambda: live_source_payloads["hackernews"])

    response = client.post("/api/feed/refresh")

    assert response.status_code == 200
    payload = response.json()
    assert payload["ingested"] == 3
    assert payload["total_items"] == 3

    feed = client.get("/api/feed")
    assert feed.status_code == 200
    items = feed.json()["items"]
    assert [item["id"] for item in items] == ["arxiv-1", "gh-trending-1", "hn-1"]
