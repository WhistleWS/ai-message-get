from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    summary: str
    title_en: str
    title_zh: str
    summary_en: str
    summary_zh: str
    source: str
    source_kind: str
    category: str
    section: str
    url: str
    score: int
    heat_score: int
    dedupe_key: str
    published_at: datetime
