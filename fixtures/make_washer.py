"""Sinh ảnh vòng đệm chuẩn cho ca thử từ ảnh đến GLB.

Chạy: python make_washer.py <thư mục ra>

input/  là thứ đưa cho thuật toán: ảnh và thông số người dùng sẽ nhập.
truth/  là số đo chuẩn chỉ test được đọc (quy tắc BR-05).
"""

import json
import sys
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image

OUTER_DIAMETER_MM = 40.0
HOLE_DIAMETER_MM = 12.0
# Lỗ lệch theo +X và dấu màu ở +Y để ảnh bị lật hay xoay đều lộ ra.
HOLE_CENTER_MM = (4.0, 0.0)
MARKER_CENTER_MM = (0.0, 13.0)
MARKER_DIAMETER_MM = 4.0
THICKNESS_MM = 3.0

IMAGE_SIZE_PX = 800
PX_PER_MM = 16.0

BACKGROUND_RGB = (255, 255, 255)
BODY_RGB = (32, 52, 58)
MARKER_RGB = (198, 40, 40)


def _disc_coverage(center_mm: tuple[float, float], diameter_mm: float) -> NDArray[np.float64]:
    """Tỷ lệ mỗi pixel nằm trong hình tròn, (800, 800), khử răng cưa một pixel."""
    offsets_mm = (np.arange(IMAGE_SIZE_PX) + 0.5 - IMAGE_SIZE_PX / 2) / PX_PER_MM
    x_mm = offsets_mm[np.newaxis, :]
    y_mm = -offsets_mm[:, np.newaxis]  # v của ảnh đi xuống, Y của vật đi lên
    distance_mm = np.hypot(x_mm - center_mm[0], y_mm - center_mm[1])
    return np.clip((diameter_mm / 2 - distance_mm) * PX_PER_MM + 0.5, 0.0, 1.0)


def _paint(
    canvas: NDArray[np.float64], coverage: NDArray[np.float64], rgb: tuple[int, int, int]
) -> None:
    canvas += coverage[..., np.newaxis] * (np.array(rgb, dtype=np.float64) - canvas)


def render_washer() -> NDArray[np.uint8]:
    canvas = np.full((IMAGE_SIZE_PX, IMAGE_SIZE_PX, 3), BACKGROUND_RGB, dtype=np.float64)
    ring = _disc_coverage((0.0, 0.0), OUTER_DIAMETER_MM) - _disc_coverage(
        HOLE_CENTER_MM, HOLE_DIAMETER_MM
    )
    _paint(canvas, ring, BODY_RGB)
    _paint(canvas, _disc_coverage(MARKER_CENTER_MM, MARKER_DIAMETER_MM), MARKER_RGB)
    return np.rint(canvas).astype(np.uint8)


def _write_json(path: Path, content: dict[str, object]) -> None:
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8", newline="\n")


def make_washer(out_dir: Path) -> None:
    input_dir = out_dir / "input"
    truth_dir = out_dir / "truth"
    input_dir.mkdir(parents=True, exist_ok=True)
    truth_dir.mkdir(parents=True, exist_ok=True)

    Image.fromarray(render_washer()).save(input_dir / "washer.png")
    _write_json(
        input_dir / "params.json",
        {"outerDiameterMm": OUTER_DIAMETER_MM, "thicknessMm": THICKNESS_MM},
    )
    _write_json(
        truth_dir / "measurements.json",
        {
            "holeDiameterMm": HOLE_DIAMETER_MM,
            "holeCenterMm": list(HOLE_CENTER_MM),
            "markerCenterMm": list(MARKER_CENTER_MM),
        },
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Cách dùng: python make_washer.py <thư mục ra>")
    make_washer(Path(sys.argv[1]))
