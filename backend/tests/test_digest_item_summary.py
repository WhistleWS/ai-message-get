from app.services.digest_service import _build_digest_item_summary


def test_build_digest_item_summary_compacts_chinese_without_ellipsis() -> None:
    summary = _build_digest_item_summary(
        title="新模型发布",
        summary="中文摘要：这是一个非常长的摘要，用来说明模型能力、价格变化、上下文窗口、推理表现，以及开发者应该关注的迁移影响和兼容性差异。",
        content="这是一个非常长的正文，里面包含更多背景、价格、场景和开发建议。",
        lang="zh",
    )

    assert summary
    assert "…" not in summary
    assert "..." not in summary
    assert summary.endswith("。")


def test_build_digest_item_summary_falls_back_to_content_when_summary_missing() -> None:
    summary = _build_digest_item_summary(
        title="Model update",
        summary="",
        content="The provider rolled out a faster model with lower latency, better coding quality, and a new price tier for heavier usage.",
        lang="en",
    )

    assert summary
    assert "..." not in summary
    assert "…" not in summary


def test_build_digest_item_summary_rewrites_truncated_github_summary() -> None:
    from app.services.digest_service import _build_digest_item_summary

    summary = _build_digest_item_summary(
        title="Yeachan-Heo/oh-my-codex",
        summary="中文摘要：Sponsor Star Yeachan-Heo / oh-my-co…",
        content="",
        lang="zh",
        source="github",
    )

    assert "…" not in summary
    assert "..." not in summary
    assert "Yeachan-Heo/oh-my-codex" in summary
