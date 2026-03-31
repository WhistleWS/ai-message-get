from app.services.sources.registry import SourceRegistry


def test_source_registry_labels_public_sources() -> None:
    registry = SourceRegistry()

    assert registry.classify("github") == "official_api"
    assert registry.classify("arxiv") == "rss_or_public"
    assert registry.classify("twitter") == "unstable_or_restricted"
