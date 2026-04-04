from __future__ import annotations

from dataclasses import dataclass

from app.core.config import Settings, get_settings


@dataclass(slots=True)
class SourceAdapterBase:
    source_name: str
    section: str
    source_kind: str
    auth_required: bool = False
    description: str = ""

    def is_enabled(self, settings: Settings | None = None) -> bool:
        return True

    def fetch_items(self) -> list[dict]:
        raise NotImplementedError

    def status(self, settings: Settings | None = None) -> dict[str, object]:
        resolved_settings = settings or get_settings()
        return {
            "source": self.source_name,
            "section": self.section,
            "source_kind": self.source_kind,
            "enabled": self.is_enabled(resolved_settings),
            "auth_required": self.auth_required,
            "last_error": None,
        }
