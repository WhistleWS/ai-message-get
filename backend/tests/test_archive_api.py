from fastapi.testclient import TestClient

from app.main import app


def test_archive_filters_by_date() -> None:
    client = TestClient(app)

    response = client.get("/api/archive?date=2026-03-30")

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) > 0
    assert all(item["published_at"].startswith("2026-03-30") for item in items)
