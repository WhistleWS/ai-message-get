from datetime import date, datetime

from sqlalchemy import Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class DailyDigest(Base):
    __tablename__ = "daily_digests"

    digest_date: Mapped[date] = mapped_column(Date, primary_key=True)
    title_en: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    title_zh: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    summary_en: Mapped[str] = mapped_column(Text, nullable=False, default="")
    summary_zh: Mapped[str] = mapped_column(Text, nullable=False, default="")
    highlights_en: Mapped[str] = mapped_column(Text, nullable=False, default="")
    highlights_zh: Mapped[str] = mapped_column(Text, nullable=False, default="")
    item_ids: Mapped[str] = mapped_column(Text, nullable=False, default="")
    item_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
