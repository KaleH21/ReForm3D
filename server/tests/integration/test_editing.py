import json
from io import BytesIO
from pathlib import Path

import pytest
import trimesh
from test_jobs import JOBS, wait_status, washer
from test_projects import API, NEW, session
from test_versions import picture


def test_exif_crop_and_rectify(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        url = f"{API}/{c.post(API, json=NEW).json()['id']}"
        asset = c.post(url + "/assets", content=picture()).json()
        view = {"assetId": asset["id"], "side": "front", "role": "build", "crop": [2, 4, 26, 30]}
        mask = c.post(url + "/tools/mask", json=view).json()
        assert (mask["widthPx"], mask["heightPx"]) == (26, 30)
        assert mask["imageFromOriented"] == [1, 0, -2, 0, 1, -4, 0, 0, 1]
        quad = {"points": [[1, 1], [24, 1], [23, 28], [2, 28]], "aspect": 1.5}
        data = c.post(url + "/tools/rectify", json={"view": view, "plane": quad}).json()
        assert (data["widthPx"] - 1) / (data["heightPx"] - 1) == pytest.approx(1.5, abs=0.05)
        quad["points"] = [[1, 1], [1, 1], [23, 28], [2, 28]]
        assert c.post(url + "/tools/rectify", json={"view": view, "plane": quad}).status_code == 422


def test_mask_edit_survives_revision_and_changes_exported_mesh(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        url, _ = washer(c)
        project = c.get(url).json()
        spec = project["draft"]
        view = spec["views"][0]
        assert c.post(url + "/tools/mask", json=view).json()["holes"] == 1
        view["edits"] = [{"action": "erase", "points": [[220, 400]], "radiusPx": 16}]
        result = c.post(url + "/tools/mask", json=view).json()
        assert result["holes"] == 2
        assert c.post(url + "/tools/mask", json={**view, "role": "check"}).status_code == 422
        assert c.put(url + "/draft", json={"draftVersion": 1, "spec": spec}).is_success
        revision = c.post(url + "/revisions", json={"draftVersion": 2}).json()
        job = c.post(url + "/jobs", json={"revisionId": revision["id"], "type": "build"}).json()
        endpoint = f"{JOBS}/{job['id']}"
        wait_status(c, endpoint, "succeeded")
        artifact = c.get(endpoint).json()["artifactId"]
        glb = c.get("/api/v1/artifacts/" + artifact + "/content").content
        metadata = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
        rear = next(m for m in metadata["materials"] if m["name"] == "back")
        assert rear["extras"]["colorSource"] == "estimated"
        assert "baseColorTexture" not in rear["pbrMetallicRoughness"]
        model = trimesh.load_scene(BytesIO(glb), file_type="glb").to_mesh()
        model.merge_vertices(merge_tex=True, merge_norm=True)
        assert model.is_watertight and model.euler_number == -2
