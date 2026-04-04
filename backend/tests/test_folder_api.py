from fastapi.testclient import TestClient


def test_folders_list_created_bookmark_folders(populated_client: TestClient) -> None:
    populated_client.post("/api/bookmarks/gh-trending-1?folder=LLM")
    populated_client.post("/api/bookmarks/arxiv-1?folder=Research")

    response = populated_client.get("/api/folders")

    assert response.status_code == 200
    payload = response.json()
    assert [folder["name"] for folder in payload["folders"]] == ["LLM", "Research"]
    assert payload["folders"][0]["count"] == 1
