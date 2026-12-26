from importlib.metadata import version

from fastapi.testclient import TestClient

from reform.main import app


def test_health_reports_installed_version() -> None:
    response = TestClient(app, base_url="http://127.0.0.1").get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": version("reform")}


def test_docs_pages_that_need_a_cdn_are_disabled() -> None:
    client = TestClient(app, base_url="http://127.0.0.1")
    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
