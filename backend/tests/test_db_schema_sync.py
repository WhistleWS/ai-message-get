import sqlite3
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect


def _create_legacy_items_table(database_path: str) -> None:
    connection = sqlite3.connect(database_path)
    try:
        connection.execute(
            """
            CREATE TABLE items (
                id VARCHAR(64) PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                summary TEXT NOT NULL,
                source VARCHAR(64) NOT NULL,
                category VARCHAR(64) NOT NULL,
                url VARCHAR(512) NOT NULL UNIQUE,
                score INTEGER,
                published_at DATETIME NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO items (id, title, summary, source, category, url, score, published_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "legacy-1",
                "Legacy title",
                "Legacy summary",
                "github",
                "repository",
                "https://github.com/example/legacy-1",
                42,
                "2026-04-04T09:00:00",
            ),
        )
        connection.commit()
    finally:
        connection.close()


def test_init_db_upgrades_legacy_sqlite_schema(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "legacy.db"
    _create_legacy_items_table(str(database_path))

    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")

    from app.core.config import get_settings
    from app.core.db import get_engine, init_db, reset_db_state
    from app.main import create_app

    get_settings.cache_clear()
    reset_db_state()

    init_db()

    columns = {column["name"] for column in inspect(get_engine()).get_columns("items")}
    assert "title_en" in columns
    assert "summary_zh" in columns
    assert "heat_score" in columns

    with TestClient(create_app()) as client:
        response = client.get("/api/feed")

    assert response.status_code == 200
    payload = response.json()
    assert payload["items"][0]["id"] == "legacy-1"
    assert payload["items"][0]["title"]

    reset_db_state()
    get_settings.cache_clear()
