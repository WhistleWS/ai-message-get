from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    database_path = tmp_path / "pulse-test.db"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")

    from app.core.config import get_settings
    from app.core.db import init_db, reset_db_state
    from app.main import create_app

    get_settings.cache_clear()
    reset_db_state()
    init_db()

    with TestClient(create_app()) as test_client:
        yield test_client

    reset_db_state()
    get_settings.cache_clear()


@pytest.fixture()
def live_source_payloads() -> dict[str, list[dict]]:
    return {
        "github": [
            {
                "id": "gh-trending-1",
                "title": "GitHub ranking shifts toward AI tooling",
                "content": "A GitHub roundup focused on practical AI developer tooling.",
                "source": "github",
                "category": "repository",
                "url": "https://github.com/example/gh-trending-1",
                "score": 98,
                "published_at": "2026-03-30T09:00:00",
            }
        ],
        "arxiv": [
            {
                "id": "arxiv-1",
                "title": "Sparse reasoning for efficient models",
                "content": "A paper on reducing inference cost while preserving reasoning quality.",
                "source": "arxiv",
                "category": "paper",
                "url": "https://arxiv.org/abs/2603.00001",
                "score": 92,
                "published_at": "2026-03-30T12:30:00",
            }
        ],
        "hackernews": [
            {
                "id": "hn-1",
                "title": "Cloud AI pricing resets competition",
                "content": "News summary tracking pricing pressure across model vendors.",
                "source": "hackernews",
                "category": "news",
                "url": "https://example.com/news-1",
                "score": 75,
                "published_at": "2026-03-29T15:00:00",
            }
        ],
    }


@pytest.fixture()
def populated_client(
    client: TestClient,
    live_source_payloads: dict[str, list[dict]],
    monkeypatch: pytest.MonkeyPatch,
) -> TestClient:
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
    return client
