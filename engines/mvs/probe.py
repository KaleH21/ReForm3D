"""Phép thử gói quét: ảnh → camera (COLMAP) → điểm dày → lưới → texture (OpenMVS), chỉ CPU.

Ảnh là hộp 60 x 40 x 30 mm vẽ tổng hợp với camera biết trước. Tỷ lệ lấy từ vị trí camera,
còn kích thước hộp chỉ dùng để chấm. In một dòng JSON, mã thoát 0 khi đạt.
"""

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pycolmap
from numpy.typing import NDArray
from synthetic import BOX_MM, Camera, write_images

OPENMVS = Path(__file__).parent / "vendor" / "openmvs-2.4.0" / "vc17" / "x64" / "Release"
IMAGE_COUNT = 24
THREADS = 2
MAX_FEATURES = 3000  # đủ để ghép, giữ thời gian so khớp thấp trên CPU
MAX_SIZE_ERROR = 0.02

Array = NDArray[np.float64]


def find_cameras(images: Path, work: Path) -> pycolmap.Reconstruction:
    database = work / "database.db"
    cpu = pycolmap.Device.cpu
    extraction = pycolmap.FeatureExtractionOptions(num_threads=THREADS, use_gpu=False)
    extraction.sift.max_num_features = MAX_FEATURES
    pycolmap.extract_features(
        database,
        images,
        camera_mode=pycolmap.CameraMode.SINGLE,
        extraction_options=extraction,
        device=cpu,
    )
    matching = pycolmap.FeatureMatchingOptions(num_threads=THREADS, use_gpu=False)
    pycolmap.match_exhaustive(database, matching_options=matching, device=cpu)
    options = pycolmap.IncrementalPipelineOptions(num_threads=THREADS, random_seed=0)
    (work / "sparse").mkdir()
    models = pycolmap.incremental_mapping(database, images, work / "sparse", options=options)
    if not models:
        raise RuntimeError("no camera could be registered")
    return max(models.values(), key=lambda model: model.num_reg_images())


def run_openmvs(tool: str, work: Path, *arguments: str) -> None:
    result = subprocess.run(
        [str(OPENMVS / f"{tool}.exe"), "-w", str(work), "--max-threads", str(THREADS), *arguments],
        cwd=work,
        capture_output=True,
        timeout=1800,
        check=False,
    )
    if result.returncode != 0:
        logs = sorted(work.glob(f"{tool}-*.log"))
        tail = logs[-1].read_text(errors="replace")[-600:] if logs else ""
        raise RuntimeError(f"{tool} exit {result.returncode}: {tail}")


def similarity(source: Array, target: Array) -> tuple[float, Array, Array]:
    """Tỷ lệ, xoay, dịch khớp nhất từ source sang target (Umeyama)."""
    mean_source, mean_target = source.mean(axis=0), target.mean(axis=0)
    a, b = source - mean_source, target - mean_target
    u, singular, vt = np.linalg.svd(b.T @ a / len(a))
    sign = np.diag([1.0, 1.0, np.sign(np.linalg.det(u @ vt))])
    rotation = u @ sign @ vt
    scale = float(np.trace(np.diag(singular) @ sign) / a.var(axis=0).sum())
    return scale, rotation, mean_target - scale * rotation @ mean_source


def count_dense_points(path: Path) -> int:
    """Chỉ cần số điểm. Mỗi điểm có danh sách camera và trọng số dài khác nhau."""
    with path.open("rb") as stream:
        for line in stream:
            if line.startswith(b"element vertex "):
                return int(line.split()[2])
            if line.strip() == b"end_header":
                break
    raise ValueError("Thiếu số điểm trong tiêu đề PLY")


def read_ply(path: Path) -> tuple[Array, int]:
    """Đỉnh và số mặt của tệp PLY nhị phân little-endian."""
    content = path.read_bytes()
    header_end = content.index(b"end_header\n") + len(b"end_header\n")
    kinds = {"float": "<f4", "double": "<f8", "uchar": "u1", "uint8": "u1", "float32": "<f4"}
    counts, fields, section = {}, [], ""
    for line in content[:header_end].decode().splitlines():
        words = line.split()
        if words[0] == "element":
            section = words[1]
            counts[section] = int(words[2])
        elif words[0] == "property" and section == "vertex":
            if words[1] == "list":
                raise ValueError("Đỉnh lưới PLY chứa danh sách có độ dài thay đổi")
            fields.append((words[2], kinds[words[1]]))
    vertices = np.frombuffer(content, np.dtype(fields), counts["vertex"], header_end)
    points = np.column_stack([vertices[axis] for axis in "xyz"]).astype(np.float64)
    return points, counts.get("face", 0)


def measure_box(points: Array) -> list[float]:
    """Kích thước từ vị trí trung vị của từng mặt, bỏ vùng gần cạnh."""
    x, y, z = points.T
    half_x, half_y, height = BOX_MM[0] / 2, BOX_MM[1] / 2, BOX_MM[2]
    middle = (z > height * 0.25) & (z < height * 0.75)

    def plane(along: Array, across: Array, half_along: float, half_across: float) -> float:
        near = middle & (np.abs(across) < half_across * 0.7)
        sides = [near & (np.abs(along - s * half_along) < half_along * 0.3) for s in (-1, 1)]
        return float(np.median(along[sides[1]]) - np.median(along[sides[0]]))

    inner = (np.abs(x) < half_x * 0.7) & (np.abs(y) < half_y * 0.7) & (z > height * 0.5)
    outer = (np.maximum(np.abs(x) / half_x, np.abs(y) / half_y) > 1.4) & (np.abs(z) < 5)
    top = float(np.median(z[inner]) - np.median(z[outer]))
    return [plane(x, y, half_x, half_y), plane(y, x, half_y, half_x), top]


def main() -> int:
    timings: dict[str, float] = {}

    def timed(name, action):
        started = time.perf_counter()
        result = action()
        timings[name] = round(time.perf_counter() - started, 1)
        return result

    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        truth: dict[str, Camera] = timed("images", lambda: write_images(work / "src", IMAGE_COUNT))
        model = timed("cameras", lambda: find_cameras(work / "src", work))
        found = {image.name: image.projection_center() for image in model.images.values()}
        names = sorted(found)
        centers = np.array([truth[name].center for name in names])
        scale, rotation, shift = similarity(np.array([found[name] for name in names]), centers)

        def to_mm(points: Array) -> Array:
            return scale * points @ rotation.T + shift

        camera_error = np.linalg.norm(to_mm(np.array([found[n] for n in names])) - centers, axis=1)

        model.write(work / "sparse")
        mvs = work / "mvs"
        timed("undistort", lambda: pycolmap.undistort_images(mvs, work / "sparse", work / "src"))
        timed(
            "convert",
            lambda: run_openmvs(
                "InterfaceCOLMAP", mvs, "-i", ".", "-o", "scene.mvs", "--image-folder", "images/"
            ),
        )
        timed(
            "densify",
            lambda: run_openmvs("DensifyPointCloud", mvs, "-i", "scene.mvs", "-o", "dense.mvs"),
        )
        dense_count = count_dense_points(mvs / "dense.ply")
        timed(
            "mesh",
            lambda: run_openmvs(
                "ReconstructMesh", mvs, "-i", "dense.mvs", "-p", "dense.ply", "-o", "mesh.ply"
            ),
        )
        vertices, faces = read_ply(mvs / "mesh.ply")
        timed(
            "texture",
            lambda: run_openmvs(
                "TextureMesh",
                mvs,
                "-i",
                "dense.mvs",
                "-m",
                "mesh.ply",
                "-o",
                "model.glb",
                "--export-type",
                "glb",
            ),
        )
        outputs = {p.name: p.stat().st_size for p in mvs.glob("model*") if p.is_file()}
        size_mm = measure_box(to_mm(vertices))
        if len(sys.argv) > 1:
            Path(sys.argv[1]).write_bytes((mvs / "model.glb").read_bytes())

    size_error = [abs(a - b) / b for a, b in zip(size_mm, BOX_MM, strict=True)]
    report = {
        "registered": f"{len(found)}/{IMAGE_COUNT}",
        "sparsePoints": model.num_points3D(),
        "reprojectionErrorPx": round(model.compute_mean_reprojection_error(), 3),
        "cameraMaxErrorMm": round(float(camera_error.max()), 3),
        "densePoints": dense_count,
        "meshFaces": faces,
        "sizeMm": [round(value, 2) for value in size_mm],
        "sizeErrorPercent": [round(100 * value, 2) for value in size_error],
        "outputs": outputs,
        "seconds": timings,
        "hasCuda": pycolmap.has_cuda,
    }
    print(json.dumps(report))
    ok = (
        len(found) == IMAGE_COUNT
        and dense_count > 0
        and faces > 0
        and outputs.get("model.glb", 0) > 0
        and all(error < MAX_SIZE_ERROR for error in size_error)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
