from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from reform.main import create_app
from reform.storage import database

ORIGIN = "http://127.0.0.1:8273"
API = "/api/v1/projects"
NEW = {"name": "Vòng đệm", "kind": "object"}


def session(root: Path) -> TestClient:
    client = TestClient(create_app(root, "once"), base_url=ORIGIN, headers={"Origin": ORIGIN})
    response = client.get("/session?code=once", follow_redirects=False)
    assert response.status_code == 303
    assert "HttpOnly" in response.headers["set-cookie"]
    assert client.get("/session?code=once").status_code == 403
    return client


def test_session_and_loopback(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path, "init"), base_url=ORIGIN) as c:
        assert c.post(API, json=NEW, headers={"Origin": ORIGIN}).status_code == 403
        assert c.get(API, headers={"Host": "example.org"}).status_code == 403
        c.get("/session?code=init", follow_redirects=False)
        assert c.post(API, json=NEW, headers={"Origin": "http://127.0.0.1:9999"}).status_code == 403
        assert c.post(API, json=NEW).status_code == 403
        assert (
            c.post(
                API, json={"name": "  ", "kind": "object"}, headers={"Origin": ORIGIN}
            ).status_code
            == 422
        )


def test_project_lifecycle(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        original = c.post(API, json=NEW).json()
        key = original["id"]
        url = f"{API}/{key}"
        assert c.patch(url, json={"name": "../Đĩa"}).status_code == 200
        source = tmp_path / "projects" / key / "sources" / "sample"
        source.write_bytes(b"abc")
        copy = c.post(url + "/duplicate").json()
        assert copy["id"] != key
        assert (tmp_path / "projects" / copy["id"] / "sources" / "sample").read_bytes() == b"abc"
        assert c.get(API, params={"q": "đĨA", "limit": 1}).json()["total"] == 2
        assert c.get(API, params={"kind": "product"}).json()["items"] == []
        dest = f"{API}/{copy['id']}"
        assert c.delete(dest).status_code == 422
        assert c.delete(dest + "?confirm=true").status_code == 204
        assert c.get(dest).status_code == 404
        assert not (tmp_path / "projects" / copy["id"]).exists()
        assert source.read_bytes() == b"abc"
    with session(tmp_path) as c:
        assert c.get(url).json()["name"] == "../Đĩa"


def test_low_space_preserves_projects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with session(tmp_path) as c:
        assert c.post(API, json=NEW).status_code == 201
    monkeypatch.setattr(database, "check_space", refuse_write)
    with session(tmp_path) as c:
        caps = c.get("/api/v1/capabilities").json()
        assert caps["readOnly"] and caps["maxPixels"] == 40_000_000
        assert c.get(API).json()["total"] == 1
        assert c.post(API, json=NEW).status_code == 503


def refuse_write(root: Path, required_bytes: int = 0) -> None:
    from reform.contracts.errors import ReformError

    raise ReformError("DISK_ALMOST_FULL")


def test_bad_upgrade_keeps_readable_backup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with session(tmp_path) as c:
        c.post(API, json=NEW)
    monkeypatch.setattr(
        database, "MIGRATIONS", (*database.MIGRATIONS, ("DROP TABLE projects", "INVALID SQL"))
    )
    with session(tmp_path) as c:
        assert c.get(API).json()["total"] == 1
        assert c.post(API, json=NEW).json()["code"] == "STORAGE_READ_ONLY"
        assert list((tmp_path / "backups").glob("*.db"))
