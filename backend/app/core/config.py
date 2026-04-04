from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = Field(default="AI & GitHub Pulse", alias="APP_NAME")
    app_env: str = Field(default="local", alias="APP_ENV")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    database_url: str = Field(
        default="sqlite:///./pulse.db",
        alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")
    x_bearer_token: str | None = Field(default=None, alias="X_BEARER_TOKEN")
    x_query: str = Field(
        default='(ai OR "artificial intelligence" OR LLM OR Claude OR ChatGPT OR Gemini) -is:retweet lang:en',
        alias="X_QUERY",
    )
    x_signal_accounts: str = Field(
        default="openai,anthropic,sama,karpathy,huggingface,ylecun",
        alias="X_SIGNAL_ACCOUNTS",
    )
    linux_do_rss_url: str = Field(
        default="https://linux.do/tag/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD.rss",
        alias="LINUX_DO_RSS_URL",
    )
    linux_do_fallback_rss_urls: str = Field(
        default="https://linux.do/tag/ai.rss,https://linux.do/latest.rss,https://linux.do/posts.rss",
        alias="LINUX_DO_FALLBACK_RSS_URLS",
    )
    refresh_schedule_hour: int = Field(default=8, alias="REFRESH_SCHEDULE_HOUR")
    refresh_scheduler_enabled: bool = Field(default=True, alias="REFRESH_SCHEDULER_ENABLED")
    refresh_timezone: str = Field(default="Asia/Shanghai", alias="REFRESH_TIMEZONE")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
