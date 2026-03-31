from fastapi.testclient import TestClient

from app.main import app


def test_feed_filters_by_source() -> None:
    client = TestClient(app)

    response = client.get("/api/feed?source=github")

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) > 0
    assert all(item["source"] == "github" for item in items)
