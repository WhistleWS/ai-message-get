from fastapi.testclient import TestClient


def test_source_status_reports_registered_adapters(client: TestClient) -> None:
    response = client.get("/api/sources/status")

    assert response.status_code == 200
    payload = response.json()
    names = [source["source"] for source in payload["sources"]]
    assert "openai_blog" in names
    assert "anthropic_blog" in names
    assert "huggingface_papers" in names
    assert "reddit" in names
    assert "x" in names
    assert "linux_do" in names


def test_source_status_marks_x_as_auth_required(client: TestClient) -> None:
    response = client.get("/api/sources/status")
    payload = response.json()
    x_status = next(source for source in payload["sources"] if source["source"] == "x")

    assert x_status["auth_required"] is True
    assert x_status["enabled"] is False
