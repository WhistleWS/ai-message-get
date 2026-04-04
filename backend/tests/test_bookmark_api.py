from fastapi.testclient import TestClient


def test_bookmark_persists_folder_assignment(populated_client: TestClient) -> None:
    response = populated_client.post("/api/bookmarks/gh-trending-1?folder=LLM")

    assert response.status_code == 200
    payload = response.json()
    assert payload["item_id"] == "gh-trending-1"
    assert payload["folder"] == "LLM"
    assert payload["bookmarked"] is True
