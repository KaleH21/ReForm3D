"""Thoát không chạy lifespan shutdown để mô phỏng mất tiến trình API."""

import json
import os
import sys
import time
from pathlib import Path

import psutil
from test_projects import API, session


def crash(root: Path, project: str, revision: str, cancel: bool) -> None:
    with session(root) as client:
        job = client.post(
            f"{API}/{project}/jobs", json={"type": "build", "revisionId": revision}
        ).json()
        folder = root / "projects" / project / "tmp" / job["id"]
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            children = psutil.Process().children(recursive=True)
            if children and folder.exists():
                time.sleep(0.1)
                children = psutil.Process().children(recursive=True)
                (folder / "model.glb").write_bytes(b"partial")
                if cancel:
                    client.post("/api/v1/jobs/" + job["id"] + "/cancel")
                sys.stdout.write(
                    json.dumps({"id": job["id"], "workers": [p.pid for p in children]})
                )
                sys.stdout.flush()
                os._exit(17)
            time.sleep(0.01)
        raise RuntimeError("Không tìm thấy worker")


if __name__ == "__main__":
    crash(Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4] == "cancel")
