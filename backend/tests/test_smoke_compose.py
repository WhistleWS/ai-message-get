from pathlib import Path


def test_compose_declares_required_services() -> None:
    compose = Path(__file__).resolve().parents[2] / "docker-compose.yml"
    text = compose.read_text(encoding="utf-8")

    assert "db:" in text
    assert "redis:" in text
    assert "api:" in text
    assert "web:" in text
