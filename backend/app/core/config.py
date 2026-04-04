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
    refresh_schedule_hour: int = Field(default=8, alias="REFRESH_SCHEDULE_HOUR")
    refresh_scheduler_enabled: bool = Field(default=True, alias="REFRESH_SCHEDULER_ENABLED")
    refresh_timezone: str = Field(default="Asia/Shanghai", alias="REFRESH_TIMEZONE")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
