from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    summary: str
    source: str
    category: str
    url: str
    score: int
    published_at: datetime
