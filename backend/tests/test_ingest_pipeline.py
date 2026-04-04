import pytest

from app.services.ingest import ingest_item
from app.services.sources.registry import SourceRegistry


class FakeBilingualProvider:
    def __init__(self) -> None:
        self.calls = 0

    def summarize_bilingual(self, title: str, content: str, source_kind: str = "news") -> dict[str, str]:
        self.calls += 1
        return {
            "title_en": f"EN::{title}",
            "title_zh": f"ZH::{title}",
            "summary_en": f"English summary::{content}",
            "summary_zh": f"中文摘要::{content}",
            "source_kind": source_kind,
        }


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


def test_ingest_persists_bilingual_payload_fields() -> None:
    provider = FakeBilingualProvider()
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

    assert item["title_zh"].startswith("ZH::")
    assert item["summary_zh"].startswith("中文摘要::")
    assert item["section"] == "papers"
    assert item["heat_score"] > 0
    assert item["dedupe_key"]
    assert item["access"] == "rss_or_public"
    assert provider.calls == 1


def test_ingest_produces_bilingual_summary_for_news() -> None:
    provider = FakeBilingualProvider()
    registry = SourceRegistry()

    item = ingest_item(
        {
            "id": "news-2",
            "title": "Funding round recap",
            "content": "Market brief",
            "source": "openai_blog",
            "category": "news",
            "url": "https://example.com/news-2",
        },
        registry=registry,
        provider=provider,
    )

    assert item["summary"].startswith("中文摘要::")
    assert item["source_kind"] == "rss_or_public"
    assert item["section"] == "news"
    assert provider.calls == 1
