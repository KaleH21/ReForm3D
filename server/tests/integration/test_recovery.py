import json
import subprocess
import sys
import time
from pathlib import Path

import psutil
import pytest
from test_jobs import JOBS, wait_status, washer
from test_projects import session

from reform.contracts.errors import ReformError
from reform.services.projects import Projects


def test_second_api_cannot_recover_active_worker(tmp_path: Path) -> None:
    with session(tmp_path), pytest.raises(ReformError) as error, Projects.open_workspace(tmp_path):
        pytest.fail("Không được mở kho hai lần")
    assert error.value.code == "STORAGE_BUSY"


@pytest.mark.parametrize(("mode", "expected"), [("run", "interrupted"), ("cancel", "cancelled")])
def test_crash_keeps_last_good_glb_and_stops_worker(
    tmp_path: Path, mode: str, expected: str
) -> None:
    with session(tmp_path) as client:
        url, revision = washer(client)
        project = url.split("/")[-1]
        first = client.post(url + "/jobs", json={"revisionId": revision, "type": "build"}).json()
        job = f"{JOBS}/{first['id']}"
        wait_status(client, job, "succeeded")
        artifact = client.get(job).json()["artifactId"]
        download = f"/api/v1/artifacts/{artifact}/content"
        good = client.get(download).content
        assert good.startswith(b"glTF")
    result = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).with_name("crash_api.py")),
            str(tmp_path),
            project,
            revision,
            mode,
        ],
        capture_output=True,
        timeout=45,
        check=False,
    )
    assert result.returncode == 17, result.stderr
    info = json.loads(result.stdout)
    assert info["workers"]
    deadline = time.monotonic() + 5
    while any(psutil.pid_exists(pid) for pid in info["workers"]) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not any(psutil.pid_exists(pid) for pid in info["workers"])
    path = tmp_path / "projects" / project
    orphan = path / "artifacts" / info["id"]
    orphan.mkdir()
    (orphan / "model.glb").write_bytes(b"orphan")
    with session(tmp_path) as client:
        lost = f"{JOBS}/{info['id']}"
        assert client.get(lost).json()["status"] == expected
        assert client.get(download).content == good
        assert not orphan.exists()
        assert not (path / "tmp" / info["id"]).exists()
        retry = client.post(lost + "/retry").json()
        wait_status(client, f"{JOBS}/{retry['id']}", "succeeded")
