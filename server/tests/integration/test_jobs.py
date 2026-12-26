import time
from io import BytesIO
from pathlib import Path

import pytest
import trimesh
from fastapi.testclient import TestClient
from PIL import Image
from test_projects import API, NEW, session

from make_washer import render_washer

JOBS = "/api/v1/jobs"


def test_cancel_before_commit_discards_validated_result(tmp_path: Path) -> None:
    from uuid import UUID

    from reform.contracts.errors import ReformError
    from reform.contracts.jobs import JobRequest
    from reform.services.jobs.queue import Queue
    from reform.services.projects import Projects

    with session(tmp_path) as c:
        url, revision = washer(c)
    queue = Queue(Projects(tmp_path))
    queue.close()
    store = queue.store
    store.enqueue(UUID(url.split("/")[-1]), JobRequest(revision_id=UUID(revision), type="build"))
    job = store.claim()
    assert job
    data = queue.artifacts.prepare(job)
    queue.stop.clear()
    result = queue.execute(job, data)
    store.validating(job.id)
    assert store.cancel(job.id).status == "cancelling"
    with pytest.raises(ReformError) as exc:
        queue.artifacts.publish(job, data.folder, result)
    store.fail(job.id, exc.value)
    assert store.get(job.id).status == "cancelled"
    assert not list((data.folder.parent.parent / "artifacts").iterdir())


def washer(c: TestClient) -> tuple[str, str]:
    project = c.post(API, json=NEW).json()
    url = f"{API}/{project['id']}"
    buf = BytesIO()
    Image.fromarray(render_washer()).save(buf, format="PNG")
    asset = c.post(url + "/assets", content=buf.getvalue()).json()
    draft = project["draft"]
    draft["views"] = [{"assetId": asset["id"], "role": "build", "side": "front"}]
    draft["scale"] = {"mode": "metric", "mmPerPx": 1 / 16}
    draft["recipe"].update(method="extrude", thicknessMm=3)
    assert c.put(url + "/draft", json={"draftVersion": 0, "spec": draft}).is_success
    rev = c.post(url + "/revisions", json={"draftVersion": 1}).json()
    return url, rev["id"]


def wait_status(c: TestClient, url: str, expected: str) -> None:
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        status = c.get(url).json()["status"]
        if status == expected:
            return
        assert status not in ("failed", "cancelled", "succeeded"), c.get(url).json()
        time.sleep(0.05)
    pytest.fail(f"Timed out waiting for {expected}")


def test_duplicate_build_uses_original_revision_and_replays_events(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        url, rev = washer(c)
        request = {"revisionId": rev, "type": "build"}
        accepted = c.post(url + "/jobs", json=request)
        assert accepted.status_code == 202, accepted.text
        job = f"{JOBS}/{accepted.json()['id']}"
        duplicate = c.post(url + "/jobs", json=request)
        assert duplicate.status_code == 200
        assert duplicate.json()["id"] == accepted.json()["id"]
        draft = c.get(url).json()["draft"]
        draft["recipe"]["thicknessMm"] = 6
        assert c.put(url + "/draft", json={"draftVersion": 1, "spec": draft}).is_success
        current = c.post(url + "/revisions", json={"draftVersion": 2}).json()
        wait_status(c, job, "succeeded")
        assert c.get(url).json()["currentRevisionId"] == current["id"] != rev
        events = c.get(job + "/events", headers={"Last-Event-ID": "1"}).text
        assert "id: 1\n" not in events
        assert "id: 2\n" in events and "validating" in events and "succeeded" in events
        done = c.post(job + "/cancel").json()
        assert done["status"] == "succeeded"
        result = f"/api/v1/artifacts/{done['artifactId']}"
        assert c.get(result).json()["revisionId"] == rev
        scene = trimesh.load_scene(BytesIO(c.get(result + "/content").content), file_type="glb")
        assert scene.extents[1] == pytest.approx(0.003)
        assert len(c.get(JOBS).json()) == 1


def test_cancel_queued_and_running_build(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        url, rev = washer(c)
        first = c.post(url + "/jobs", json={"revisionId": rev, "type": "build"}).json()
        job = f"{JOBS}/{first['id']}"
        wait_status(c, job, "running")
        second = c.post(url + "/jobs", json={"revisionId": rev, "type": "export"}).json()
        assert second["status"] == "queued"
        assert c.post(f"{JOBS}/{second['id']}/cancel").json()["status"] == "cancelled"
        c.post(job + "/cancel")
        wait_status(c, job, "cancelled")
        assert c.get(job).json()["artifactId"] is None
        retry = c.post(job + "/retry").json()
        assert retry["retryOf"] == first["id"]
        wait_status(c, f"{JOBS}/{retry['id']}", "succeeded")
