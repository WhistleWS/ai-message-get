from app.services.llm.bilingual import summarize_bilingual_text


def test_bilingual_summary_text_returns_language_pair() -> None:
    result = summarize_bilingual_text(
        title="OpenAI launches a new model",
        content="The release focuses on practical reasoning and speed.",
        source_kind="news",
    )

    assert result["title_zh"]
    assert result["summary_zh"].startswith("中文摘要")
    assert result["title_en"]
    assert result["summary_en"].startswith("English summary")


def test_bilingual_summary_text_keeps_github_summaries_complete_without_ellipsis() -> None:
    result = summarize_bilingual_text(
        title="example/oh-my-codex",
        content="Sponsor Star example / oh-my-codex Open source AI coding assistant for local workflows and prompt iteration.",
        source_kind="official_api",
    )

    assert "…" not in result["summary_zh"]
    assert "..." not in result["summary_zh"]
    assert "GitHub" in result["summary_zh"] or "项目" in result["summary_zh"]
