from fastapi.testclient import TestClient
from app.core.config import get_settings


def test_sections_endpoint_groups_sources_by_mix(populated_client: TestClient, monkeypatch) -> None:
    from app.services.sources import anthropic_blog, huggingface_papers, openai_blog, reddit, x

    monkeypatch.setattr(
        openai_blog,
        "fetch_openai_blog_items",
        lambda: [
            {
                "id": "openai-1",
                "title": "OpenAI release",
                "content": "OpenAI news content",
                "source": "openai_blog",
                "category": "news",
                "url": "https://openai.com/news/example",
                "score": 90,
                "published_at": "2026-04-02T09:00:00",
            }
        ],
    )
    monkeypatch.setattr(
        anthropic_blog,
        "fetch_anthropic_blog_items",
        lambda: [
            {
                "id": "anthropic-1",
                "title": "Anthropic release",
                "content": "Anthropic newsroom content",
                "source": "anthropic_blog",
                "category": "news",
                "url": "https://anthropic.com/news/example",
                "score": 80,
                "published_at": "2026-04-02T08:00:00",
            }
        ],
    )
    monkeypatch.setattr(
        huggingface_papers,
        "fetch_huggingface_papers_items",
        lambda: [
            {
                "id": "hf-1",
                "title": "HF paper",
                "content": "HF paper content",
                "source": "huggingface_papers",
                "category": "paper",
                "url": "https://huggingface.co/papers/example",
                "score": 70,
                "published_at": "2026-04-02T07:00:00",
            }
        ],
    )
    monkeypatch.setattr(
        reddit,
        "fetch_reddit_items",
        lambda: [
            {
                "id": "reddit-1",
                "title": "Community discussion",
                "content": "A reddit discussion",
                "source": "reddit",
                "category": "community",
                "url": "https://reddit.com/r/artificial/comments/example",
                "score": 110,
                "published_at": "2026-04-02T06:00:00",
            }
        ],
    )
    monkeypatch.setattr(
        x,
        "fetch_x_items",
        lambda: [
            {
                "id": "x-1",
                "title": "X hot take",
                "content": "A hot AI post",
                "source": "x",
                "category": "community",
                "url": "https://x.com/example/status/1",
                "score": 130,
                "published_at": "2026-04-02T05:00:00",
            }
        ],
    )

    monkeypatch.setenv("X_BEARER_TOKEN", "test-token")
    get_settings.cache_clear()
    try:
        populated_client.post("/api/feed/refresh")
        response = populated_client.get("/api/feed/sections")

        assert response.status_code == 200
        payload = response.json()
        assert payload["top_signals"][0]["id"] == "x-1"
        section_keys = [section["key"] for section in payload["sections"]]
        assert "news" in section_keys
        assert "papers" in section_keys
        assert "community" in section_keys
        assert "github" in section_keys
    finally:
        get_settings.cache_clear()
