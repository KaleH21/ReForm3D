from io import BytesIO
from pathlib import Path
from uuid import uuid4

from PIL import Image
from test_jobs import JOBS, wait_status, washer
from test_projects import session


def test_interactive_camera_while_building(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        url, rev = washer(c)
        endpoint = url + "/preview"
        camera = {"draftVersion": 1, "clientId": str(uuid4()), "sequence": 1, "sizePx": 256}
        front = c.post(endpoint, json=camera)
        assert front.status_code == 200, front.text[:100]
        assert Image.open(BytesIO(front.content)).size == (256, 256)
        heavy = c.post(url + "/jobs", json={"type": "build", "revisionId": rev}).json()
        job = f"{JOBS}/{heavy['id']}"
        wait_status(c, job, "running")
        side = c.post(endpoint, json={**camera, "sequence": 3, "yawDeg": 90})
        assert side.status_code == 200 and side.content != front.content
        assert c.get(job).json()["status"] in {"running", "validating"}
        assert c.post(endpoint, json={**camera, "sequence": 2}).status_code == 409
        draft = c.get(url).json()["draft"]
        draft["recipe"]["thicknessMm"] = 6
        assert c.put(url + "/draft", json={"draftVersion": 1, "spec": draft}).is_success
        assert c.post(endpoint, json={**camera, "sequence": 4}).status_code == 409
        thicker = c.post(endpoint, json={**camera, "draftVersion": 2, "sequence": 5, "yawDeg": 90})
        assert thicker.status_code == 200 and thicker.content != side.content
        wait_status(c, job, "succeeded")


def test_preview_process_can_restart(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        url, _ = washer(c)
        camera = {"draftVersion": 1, "clientId": str(uuid4()), "sequence": 1, "sizePx": 256}
        first = c.post(url + "/preview", json=camera)
        assert first.status_code == 200
        from fastapi import FastAPI

        assert isinstance(c.app, FastAPI)
        worker = c.app.state.interactive.child
        worker.kill()
        worker.wait(timeout=5)
        restarted = c.post(url + "/preview", json={**camera, "sequence": 2})
        assert restarted.status_code == 200 and restarted.content == first.content
        zoom = c.post(url + "/preview", json={**camera, "sequence": 3, "zoom": 1.4})
        assert zoom.is_success and zoom.content != first.content
        wire = c.post(url + "/preview", json={**camera, "sequence": 4, "wireframe": True})
        assert wire.is_success and wire.content != first.content
        draft = c.get(url).json()["draft"]
        draft["scale"] = {"mode": "relative"}
        assert c.put(url + "/draft", json={"draftVersion": 1, "spec": draft}).is_success
        assert c.post(
            url + "/preview", json={**camera, "draftVersion": 2, "sequence": 5}
        ).is_success
        rev = c.post(url + "/revisions", json={"draftVersion": 2}).json()
        assert (
            c.post(url + "/jobs", json={"type": "build", "revisionId": rev["id"]}).status_code
            == 422
        )
