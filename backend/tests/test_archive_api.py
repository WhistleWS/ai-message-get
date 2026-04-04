from fastapi.testclient import TestClient


def test_archive_filters_by_date(populated_client: TestClient) -> None:
    response = populated_client.get("/api/archive?date=2026-03-30")

    assert response.status_code == 200
    items = response.json()["items"]
    assert [item["id"] for item in items] == ["arxiv-1", "gh-trending-1"]
