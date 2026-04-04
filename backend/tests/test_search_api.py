from fastapi.testclient import TestClient


def test_search_matches_title_and_summary(populated_client: TestClient) -> None:
    response = populated_client.get("/api/search?q=github")

    assert response.status_code == 200
    items = response.json()["items"]
    assert [item["id"] for item in items] == ["gh-trending-1"]
