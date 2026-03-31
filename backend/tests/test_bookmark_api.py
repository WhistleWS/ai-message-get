from fastapi.testclient import TestClient

from app.main import app


def test_bookmark_persists_folder_assignment() -> None:
    client = TestClient(app)

    response = client.post("/api/bookmarks/gh-trending-1?folder=LLM")

    assert response.status_code == 200
    payload = response.json()
    assert payload["item_id"] == "gh-trending-1"
    assert payload["folder"] == "LLM"
    assert payload["bookmarked"] is True
