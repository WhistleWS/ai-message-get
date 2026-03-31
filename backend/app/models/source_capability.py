from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class SourceCapability(Base):
    __tablename__ = "source_capabilities"

    source: Mapped[str] = mapped_column(String(64), primary_key=True)
    supports_summary: Mapped[bool] = mapped_column(Boolean, default=True)
    supports_archive: Mapped[bool] = mapped_column(Boolean, default=True)
    supports_search: Mapped[bool] = mapped_column(Boolean, default=True)
