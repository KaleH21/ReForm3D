from io import BytesIO
from pathlib import Path

from PIL import Image
from test_projects import API, NEW, session


def picture() -> bytes:
    buf = BytesIO()
    exif = Image.Exif()
    exif[274] = 6
    exif[270] = "private"
    Image.new("RGB", (40, 30), "red").save(buf, format="JPEG", exif=exif)
    return buf.getvalue()


def test_images_and_duplicate_are_independent(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        p = c.post(API, json=NEW).json()
        url = f"{API}/{p['id']}"
        image = picture()
        assert c.post(url + "/assets", content=b"invalid").status_code == 415
        a = c.post(url + "/assets", content=image).json()
        assert c.post(url + "/assets", content=image).json() == a
        assert a["widthPx"] == 30 and a["heightPx"] == 40
        get = f"/api/v1/assets/{a['id']}/content"
        assert c.get(get + "?variant=original").content == image
        with Image.open(BytesIO(c.get(get + "?variant=thumb").content)) as thumb:
            assert not thumb.getexif()
            assert thumb.size == (30, 40)
        draft = p["draft"]
        draft["views"] = [{"assetId": a["id"], "side": "front", "role": "build"}]
        assert c.put(url + "/draft", json={"draftVersion": 0, "spec": draft}).status_code == 200
        copy = c.post(url + "/duplicate").json()
        other = copy["draft"]["views"][0]["assetId"]
        assert other != a["id"]
        assert c.delete(url + "?confirm=true").status_code == 204
        assert c.get(get).status_code == 404
        assert c.get(f"/api/v1/assets/{other}/content?variant=original").content == image


def test_two_tabs_can_save_a_branch_without_overwriting(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        p = c.post(API, json=NEW).json()
        url = f"{API}/{p['id']}"
        spec = p["draft"]
        spec["recipe"].update(method="extrude", thicknessMm=3)
        first = c.put(url + "/draft", json={"draftVersion": 0, "spec": spec}).json()
        assert first["draftVersion"] == 1
        old = c.post(url + "/revisions", json={"draftVersion": 1}).json()
        assert c.post(url + "/revisions", json={"draftVersion": 1}).json() == old
        spec["recipe"]["thicknessMm"] = 6
        assert c.put(url + "/draft", json={"draftVersion": 1, "spec": spec}).status_code == 200
        spec["recipe"]["thicknessMm"] = 9
        assert c.put(url + "/draft", json={"draftVersion": 1, "spec": spec}).status_code == 409
        assert c.post(url + "/revisions", json={"draftVersion": 1}).status_code == 409
        branch = c.post(
            url + "/revisions", json={"draftVersion": 1, "branch": spec, "parentId": old["id"]}
        ).json()
        assert branch["parentId"] == old["id"]
        assert branch["spec"]["recipe"]["thicknessMm"] == 9
    with session(tmp_path) as c:
        loaded = c.get(url).json()
        assert loaded["currentRevisionId"] == old["id"]
        assert loaded["draft"]["recipe"]["thicknessMm"] == 6
        assert c.get(url + "/revisions").json() == [branch, old]
        assert old["spec"]["recipe"]["thicknessMm"] == 3


def test_consent_precedes_character_decode(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        key = c.post(API, json={"kind": "character", "name": "A"}).json()["id"]
        url = f"{API}/{key}/assets"
        assert c.post(url, content=b"invalid").json()["code"] == "CONSENT_REQUIRED"
        assert c.post(url + "?consent=true", content=picture()).status_code == 200


def test_upload_limits_and_invalid_sources(tmp_path: Path) -> None:
    with session(tmp_path) as c:
        p = c.post(API, json=NEW).json()
        url = f"{API}/{p['id']}"
        assert c.post(url + "/assets", content=bytes(32 * 1024 * 1024 + 1)).status_code == 413
        frames = [Image.new("RGB", (4, 4), color) for color in ("red", "blue")]
        animated = BytesIO()
        frames[0].save(animated, format="PNG", save_all=True, append_images=frames[1:])
        assert c.post(url + "/assets", content=animated.getvalue()).status_code == 415
        assert not list(tmp_path.glob("import-*"))
        assert not list((tmp_path / "projects" / p["id"] / "sources").iterdir())
        spec = p["draft"]
        spec["views"] = [{"assetId": p["id"], "side": "front", "role": "build"}]
        assert c.put(url + "/draft", json={"draftVersion": 0, "spec": spec}).status_code == 422
        assert c.get(url).json()["draftVersion"] == 0
