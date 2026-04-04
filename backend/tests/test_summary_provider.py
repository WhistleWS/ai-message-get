import pytest

from app.services.llm.bilingual import LocalBilingualSummaryProvider
from app.services.llm.provider import SummaryProvider


def test_summary_provider_requires_bilingual_implementation() -> None:
    provider = SummaryProvider()

    with pytest.raises(NotImplementedError):
        provider.summarize_bilingual("Agent memory", "Deep dive content")


def test_local_bilingual_summary_provider_returns_zh_and_en() -> None:
    provider = LocalBilingualSummaryProvider()

    result = provider.summarize_bilingual("Agent memory", "Deep dive content")

    assert result["title_zh"]
    assert result["summary_zh"].startswith("中文摘要")
    assert result["summary_en"].startswith("English summary")
