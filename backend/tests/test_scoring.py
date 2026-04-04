from datetime import UTC, datetime, timedelta

from app.services.scoring import build_dedupe_key, compute_heat_score, section_for


def test_section_mapping_covers_new_sources() -> None:
    assert section_for("openai_blog", "news") == "news"
    assert section_for("huggingface_papers", "paper") == "papers"
    assert section_for("reddit", "community") == "community"
    assert section_for("github", "repository") == "github"
    assert section_for("linux_do", "community") == "community"


def test_heat_score_ranks_more_recent_items_higher() -> None:
    newer = compute_heat_score(
        {
            "source": "openai_blog",
            "score": 10,
            "published_at": datetime.now(UTC).replace(tzinfo=None).isoformat(),
        }
    )
    older = compute_heat_score(
        {
            "source": "openai_blog",
            "score": 10,
            "published_at": (datetime.now(UTC) - timedelta(days=30)).replace(tzinfo=None).isoformat(),
        }
    )

    assert newer > older


def test_dedupe_key_is_stable_for_same_payload() -> None:
    key_a = build_dedupe_key("Agent memory", "https://example.com/a", "openai_blog")
    key_b = build_dedupe_key("Agent memory", "https://example.com/a", "openai_blog")

    assert key_a == key_b
