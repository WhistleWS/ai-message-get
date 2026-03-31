import pytest

from app.services.llm.provider import SummaryProvider


def test_summary_provider_requires_implementation() -> None:
    provider = SummaryProvider()

    with pytest.raises(NotImplementedError):
        provider.summarize("Agent memory", "Deep dive content")
