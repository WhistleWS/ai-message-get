from datetime import datetime

import pytest


def test_bootstrap_feed_refreshes_when_daily_window_was_missed(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.services import sync_service

    refresh_calls: list[bool] = []

    monkeypatch.setattr(sync_service.feed_service, "has_items", lambda: True)
    monkeypatch.setattr(sync_service, "get_last_refresh_at", lambda: datetime(2026, 4, 4, 7, 30, 0))
    monkeypatch.setattr(sync_service, "refresh_feed", lambda *args, **kwargs: refresh_calls.append(True))

    sync_service.bootstrap_feed(now=datetime(2026, 4, 4, 9, 0, 0))

    assert refresh_calls == [True]


def test_bootstrap_feed_skips_refresh_before_daily_window(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.services import sync_service

    refresh_calls: list[bool] = []

    monkeypatch.setattr(sync_service.feed_service, "has_items", lambda: True)
    monkeypatch.setattr(sync_service, "get_last_refresh_at", lambda: datetime(2026, 4, 3, 8, 0, 0))
    monkeypatch.setattr(sync_service, "refresh_feed", lambda *args, **kwargs: refresh_calls.append(True))

    sync_service.bootstrap_feed(now=datetime(2026, 4, 4, 7, 59, 0))

    assert refresh_calls == []


def test_seconds_until_next_refresh_targets_next_8am() -> None:
    from app.services.sync_service import seconds_until_next_refresh

    assert seconds_until_next_refresh(datetime(2026, 4, 4, 7, 30, 0), scheduled_hour=8) == 1800
    assert seconds_until_next_refresh(datetime(2026, 4, 4, 8, 30, 0), scheduled_hour=8) == 84600


def test_refresh_feed_records_successful_run(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "scheduler.db"
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")

    from app.core.config import get_settings
    from app.core.db import init_db, reset_db_state
    from app.services import sync_service
    from app.services.sources import anthropic_blog, arxiv, github, hackernews, huggingface_papers, openai_blog, reddit, x

    get_settings.cache_clear()
    reset_db_state()
    init_db()

    payload = [
        {
            "id": "gh-1",
            "title": "GitHub AI pulse",
            "content": "Roundup",
            "source": "github",
            "category": "repository",
            "url": "https://github.com/example/gh-1",
            "score": 99,
            "published_at": "2026-04-04T08:00:00",
        }
    ]
    monkeypatch.setattr(github, "fetch_github_items", lambda: payload)
    monkeypatch.setattr(arxiv, "fetch_arxiv_items", lambda: [])
    monkeypatch.setattr(hackernews, "fetch_hackernews_items", lambda: [])
    monkeypatch.setattr(openai_blog, "fetch_openai_blog_items", lambda: [])
    monkeypatch.setattr(anthropic_blog, "fetch_anthropic_blog_items", lambda: [])
    monkeypatch.setattr(huggingface_papers, "fetch_huggingface_papers_items", lambda: [])
    monkeypatch.setattr(reddit, "fetch_reddit_items", lambda: [])
    monkeypatch.setattr(x, "fetch_x_items", lambda: [])

    assert sync_service.get_last_refresh_at() is None

    sync_service.refresh_feed(now=datetime(2026, 4, 4, 8, 5, 0))

    assert sync_service.get_last_refresh_at() == datetime(2026, 4, 4, 8, 5, 0)

    reset_db_state()
    get_settings.cache_clear()
