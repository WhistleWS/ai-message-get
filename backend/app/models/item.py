from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Item(Base):
    __tablename__ = "items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    title_en: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    title_zh: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    summary_en: Mapped[str] = mapped_column(Text, nullable=False, default="")
    summary_zh: Mapped[str] = mapped_column(Text, nullable=False, default="")
    source: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_kind: Mapped[str] = mapped_column(String(32), nullable=False, default="public")
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    section: Mapped[str] = mapped_column(String(32), nullable=False, index=True, default="news")
    url: Mapped[str] = mapped_column(String(512), nullable=False, unique=True)
    score: Mapped[int] = mapped_column(Integer, default=0)
    heat_score: Mapped[int] = mapped_column(Integer, default=0, index=True)
    dedupe_key: Mapped[str] = mapped_column(String(128), nullable=False, index=True, default="")
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
