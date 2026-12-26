"""Chạy trình duyệt trên bản build và kho dữ liệu tạm."""

import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles
from PIL import Image

from reform.main import create_app

ROOT = Path(__file__).resolve().parents[1]


def run(folder: Path) -> int:
    code = secrets.token_urlsafe()
    app = create_app(folder, code)
    app.mount("/", StaticFiles(directory=ROOT / "web/dist", html=True))
    subprocess.run([sys.executable, "fixtures/make_washer.py", str(folder)], check=True)
    source = next((folder / "input").glob("*.png"))
    # Ảnh mặt sau riêng, lệch khung và khác độ phân giải. Dấu xanh ở góc trên trái.
    import numpy as np

    y, x = np.ogrid[:410, :440]
    u, v = x + 0.5 - 194, y + 0.5 - 212
    body = (u * u + v * v < 160**2) & ((u + 32) ** 2 + v * v > 48**2)
    back = np.zeros((410, 440, 4), dtype=np.uint8)
    back[body] = (60, 140, 110, 255)
    back[(u + 80) ** 2 + (v + 80) ** 2 < 16**2] = (30, 100, 200, 255)
    Image.fromarray(back).save(folder / "back.png")
    with Image.open(source) as photo:
        # Chừa mép phải để nhận ra hướng EXIF ngay từ kích thước ảnh.
        padded = Image.new("RGB", (864, 800), "white")
        padded.paste(photo)
        exif = Image.Exif()
        exif[274] = 6
        padded.transpose(Image.Transpose.ROTATE_90).save(folder / "exif.jpg", exif=exif, quality=98)
    server = uvicorn.Server(uvicorn.Config(app, access_log=False, log_level="error"))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{listener.getsockname()[1]}/session?code={code}"
        worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = time.monotonic() + 10
            while not server.started:
                if not worker.is_alive() or time.monotonic() > deadline:
                    raise RuntimeError("API chưa sẵn sàng")
                time.sleep(0.05)
            status = subprocess.run(
                [
                    "node",
                    "web/e2e/library.mjs",
                    url,
                    str(source),
                    str(folder / "back.png"),
                    str(folder / "exif.jpg"),
                ],
                timeout=180,
                check=False,
            ).returncode
            if status:
                return status
            import trimesh

            for size in (3, 6):
                file = folder / f"washer-{size}.glb"
                import json

                report = json.loads(
                    subprocess.run(
                        ["node", "tools/validate-gltf.mjs", str(file)],
                        check=True,
                        capture_output=True,
                    ).stdout
                )
                issues = report["issues"]
                assert issues["numErrors"] == issues["numWarnings"] == 0, issues
                assert all(m["code"] == "IMAGE_NPOT_DIMENSIONS" for m in issues["messages"]), issues
                raw = file.read_bytes()
                gltf = json.loads(raw[20 : 20 + int.from_bytes(raw[12:16], "little")])
                assert {m["name"]: m["extras"]["colorSource"] for m in gltf["materials"]} == {
                    "front": "photo",
                    "back": "photo",
                    "side": "estimated",
                }
                scene = trimesh.load_scene(file, process=False)
                parts = {p.visual.material.name: p for p in scene.geometry.values()}
                for name, point, color in [
                    ("front", [0, 0, -13], (198, 40, 40)),
                    ("back", [10, -size, -10], (30, 100, 200)),
                    ("back", [-10, -size, -10], (60, 140, 110)),
                ]:
                    part = parts[name]
                    weights = trimesh.triangles.points_to_barycentric(
                        part.triangles, np.tile(np.array(point) / 1000, (len(part.faces), 1))
                    )
                    face = np.flatnonzero((weights >= -1e-7).all(axis=1))[0]
                    s, t = weights[face] @ part.visual.uv[part.faces[face]]
                    photo = part.visual.material.baseColorTexture
                    assert (
                        photo.getpixel((int(s * photo.width), int((1 - t) * photo.height))) == color
                    )
                side = parts["side"].visual
                assert side.material.baseColorTexture.getpixel((0, 0)) == (255, 128, 0)
                np.testing.assert_allclose(np.ptp(side.uv, axis=0), [1, 1])
                model = scene.to_mesh()
                model.merge_vertices(merge_tex=True, merge_norm=True)
                assert model.is_volume and model.euler_number == -2
                x, y, z = model.extents * 1000
                assert abs(y - size) < 0.001 and abs(x - 40) < 0.2 and abs(z - 40) < 0.2
                points = model.vertices[:, [0, 2]] * 1000
                # Tách thành lỗ chuẩn khỏi viền ngoài và lỗ vừa thêm bên trái.
                ring = points[(np.linalg.norm(points, axis=1) < 14) & (points[:, 0] > -6)]
                center = (ring.min(axis=0) + ring.max(axis=0)) / 2
                assert np.allclose(center, [4, 0], atol=0.065)
                assert np.allclose(np.ptp(ring, axis=0), [12, 12], atol=0.13)
                print("Hole center", center, "diameter", np.ptp(ring, axis=0))
                print("GLB mm", x, y, z, "Euler", model.euler_number)
            return 0
        finally:
            server.should_exit = True
            worker.join(timeout=10)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        sys.exit(run(Path(work)))
