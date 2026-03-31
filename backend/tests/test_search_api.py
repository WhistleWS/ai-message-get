from fastapi.testclient import TestClient

from app.main import app


def test_search_matches_title_and_summary() -> None:
    client = TestClient(app)

    response = client.get("/api/search?q=github")

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) > 0
    assert all(
        "github" in f"{item['title']} {item['summary']}".lower()
        for item in items
    )
