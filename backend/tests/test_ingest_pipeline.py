import pytest

from app.services.ingest import ingest_item
from app.services.sources.registry import SourceRegistry


class FakeSummaryProvider:
    def __init__(self) -> None:
        self.calls = 0

    def summarize(self, title: str, content: str) -> str:
        self.calls += 1
        return f"summary::{title}"


@pytest.fixture(autouse=True)
def init_test_database(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    database_path = tmp_path / "ingest-test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")

    from app.core.config import get_settings
    from app.core.db import init_db, reset_db_state

    get_settings.cache_clear()
    reset_db_state()
    init_db()

    yield

    reset_db_state()
    get_settings.cache_clear()


def test_ingest_uses_summary_for_papers() -> None:
    provider = FakeSummaryProvider()
    registry = SourceRegistry()

    item = ingest_item(
        {
            "id": "arxiv-2",
            "title": "Agent memory at scale",
            "content": "Dense technical paper content",
            "source": "arxiv",
            "category": "paper",
            "url": "https://arxiv.org/abs/2603.00002",
        },
        registry=registry,
        provider=provider,
    )

    assert item["summary"] == "summary::Agent memory at scale"
    assert item["access"] == "rss_or_public"
    assert provider.calls == 1


def test_ingest_skips_summary_for_news() -> None:
    provider = FakeSummaryProvider()
    registry = SourceRegistry()

    item = ingest_item(
        {
            "id": "news-2",
            "title": "Funding round recap",
            "content": "Market brief",
            "source": "blog",
            "category": "news",
            "url": "https://example.com/news-2",
        },
        registry=registry,
        provider=provider,
    )

    assert item["summary"] == "Market brief"
    assert item["access"] == "rss_or_public"
    assert provider.calls == 0
