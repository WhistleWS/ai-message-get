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
    assert payload["detail_summary"]
    assert len(payload["highlights"]) >= 1
    assert payload["sources"][0]["count"] >= 1
    assert payload["sections"][0]["summary"]
    assert payload["sections"][0]["items"][0]["url"].startswith("http")


def test_daily_digest_localizes_to_english(populated_client: TestClient) -> None:
    response = populated_client.get("/api/digest/today?lang=en")

    assert response.status_code == 200
    payload = response.json()
    assert payload["title"].startswith("Daily AI Brief")
    assert "Collected" in payload["summary"]
    assert "Today" in payload["detail_summary"]
    assert payload["sections"][0]["title"]


def test_daily_digest_orders_sections_and_limits_items(client: TestClient, monkeypatch) -> None:
    from app.services.sources import anthropic_blog, arxiv, github, hackernews, huggingface_papers, linux_do, openai_blog, reddit, x

    monkeypatch.setattr(
        github,
        "fetch_github_items",
        lambda: [
            {
                "id": f"gh-{index}",
                "title": f"GitHub item {index}",
                "content": "GitHub project update",
                "source": "github",
                "category": "repository",
                "url": f"https://github.com/example/gh-{index}",
                "score": 90 - index,
                "published_at": f"2026-04-04T0{index}:00:00",
            }
            for index in range(4)
        ],
    )
    monkeypatch.setattr(
        linux_do,
        "fetch_linux_do_items",
        lambda: [
            {
                "id": f"linux-{index}",
                "title": f"Linux post {index}",
                "content": "Community discussion",
                "source": "linux_do",
                "category": "community",
                "url": f"https://linux.do/t/topic/{index}",
                "score": 100 - index,
                "published_at": f"2026-04-04T{10 + index:02d}:00:00",
            }
            for index in range(7)
        ],
    )
    monkeypatch.setattr(
        openai_blog,
        "fetch_openai_blog_items",
        lambda: [
            {
                "id": f"openai-{index}",
                "title": f"OpenAI news {index}",
                "content": "Company update",
                "source": "openai_blog",
                "category": "news",
                "url": f"https://openai.com/news/{index}",
                "score": 80 - index,
                "published_at": f"2026-04-04T{index:02d}:30:00",
            }
            for index in range(6)
        ],
    )
    monkeypatch.setattr(
        arxiv,
        "fetch_arxiv_items",
        lambda: [
            {
                "id": f"paper-{index}",
                "title": f"Paper {index}",
                "content": "Research finding",
                "source": "arxiv",
                "category": "paper",
                "url": f"https://arxiv.org/abs/2604.{index:05d}",
                "score": 70 - index,
                "published_at": f"2026-04-04T0{index + 4}:00:00",
            }
            for index in range(4)
        ],
    )
    monkeypatch.setattr(hackernews, "fetch_hackernews_items", lambda: [])
    monkeypatch.setattr(anthropic_blog, "fetch_anthropic_blog_items", lambda: [])
    monkeypatch.setattr(huggingface_papers, "fetch_huggingface_papers_items", lambda: [])
    monkeypatch.setattr(reddit, "fetch_reddit_items", lambda: [])
    monkeypatch.setattr(x, "fetch_x_items", lambda: [])

    refresh = client.post("/api/feed/refresh")
    assert refresh.status_code == 200

    response = client.get("/api/digest/today?lang=zh")

    assert response.status_code == 200
    payload = response.json()
    assert [section["key"] for section in payload["sections"]] == ["community", "github", "news", "papers"]
    assert payload["sections"][0]["count"] == 7
    assert len(payload["sections"][0]["items"]) == 6
    assert payload["sections"][1]["count"] == 4
    assert len(payload["sections"][1]["items"]) == 4
    assert payload["sections"][2]["count"] == 6
    assert len(payload["sections"][2]["items"]) == 5
    assert payload["sections"][3]["count"] == 4
    assert len(payload["sections"][3]["items"]) == 3
