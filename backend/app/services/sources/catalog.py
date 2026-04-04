from __future__ import annotations

from app.core.config import Settings, get_settings
from app.services.sources.anthropic_blog import AnthropicBlogSourceAdapter
from app.services.sources.arxiv import ArxivSourceAdapter
from app.services.sources.github import GitHubSourceAdapter
from app.services.sources.hackernews import HackerNewsSourceAdapter
from app.services.sources.huggingface_papers import HuggingFacePapersSourceAdapter
from app.services.sources.linux_do import LinuxDoSourceAdapter
from app.services.sources.openai_blog import OpenAIBlogSourceAdapter
from app.services.sources.reddit import RedditSourceAdapter
from app.services.sources.x import XSourceAdapter


def list_source_adapters() -> list:
    return [
        GitHubSourceAdapter(),
        ArxivSourceAdapter(),
        OpenAIBlogSourceAdapter(),
        AnthropicBlogSourceAdapter(),
        HuggingFacePapersSourceAdapter(),
        LinuxDoSourceAdapter(),
        HackerNewsSourceAdapter(),
        RedditSourceAdapter(),
        XSourceAdapter(),
    ]


def list_enabled_source_adapters(settings: Settings | None = None) -> list:
    resolved = settings or get_settings()
    return [adapter for adapter in list_source_adapters() if adapter.is_enabled(resolved)]


def source_statuses(settings: Settings | None = None) -> list[dict[str, object]]:
    resolved = settings or get_settings()
    return [adapter.status(resolved) for adapter in list_source_adapters()]
