from fastapi.testclient import TestClient


def test_daily_digest_is_generated_after_refresh(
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

    refresh = client.post("/api/feed/refresh")
    assert refresh.status_code == 200

    response = client.get("/api/digest/today?lang=zh")

    assert response.status_code == 200
    payload = response.json()
    assert payload["item_count"] == 3
    assert payload["source_count"] == 3
    assert payload["title"].startswith("每日 AI 摘要")
    assert payload["summary"]
    assert len(payload["highlights"]) >= 1


def test_daily_digest_localizes_to_english(populated_client: TestClient) -> None:
    response = populated_client.get("/api/digest/today?lang=en")

    assert response.status_code == 200
    payload = response.json()
    assert payload["title"].startswith("Daily AI Brief")
    assert "Collected" in payload["summary"]
