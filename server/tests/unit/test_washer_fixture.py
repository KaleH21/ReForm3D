import hashlib
import json
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from make_washer import make_washer

PX_PER_MM = 16.0


def _hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*")
        if path.is_file()
    }


def _centroid_mm(mask: NDArray[np.bool_]) -> tuple[float, float]:
    v, u = np.nonzero(mask)
    half = mask.shape[0] / 2
    return (u.mean() + 0.5 - half) / PX_PER_MM, (half - v.mean() - 0.5) / PX_PER_MM


def test_two_runs_produce_identical_files(tmp_path: Path) -> None:
    make_washer(tmp_path / "a")
    make_washer(tmp_path / "b")
    first = _hashes(tmp_path / "a")
    assert sorted(first) == ["input/params.json", "input/washer.png", "truth/measurements.json"]
    assert first == _hashes(tmp_path / "b")


def test_image_matches_the_nominal_measurements(tmp_path: Path) -> None:
    make_washer(tmp_path)
    rgb = np.asarray(Image.open(tmp_path / "input" / "washer.png"), dtype=np.int16)
    material = rgb.sum(axis=2) < 384
    marker = (rgb[..., 0] - rgb[..., 1] > 80) & material

    columns = np.nonzero(material.any(axis=0))[0]
    assert abs((columns[-1] - columns[0] + 1) / PX_PER_MM - 40.0) <= 0.2

    # Lỗ là phần nền nằm hẳn bên trong đường tròn ngoài.
    centres = (np.arange(rgb.shape[0]) + 0.5 - rgb.shape[0] / 2) / PX_PER_MM
    inside = np.hypot(centres[np.newaxis, :], centres[:, np.newaxis]) < 19.0
    hole = inside & ~material
    diameter_mm = 2 * np.sqrt(hole.sum() / np.pi) / PX_PER_MM

    assert abs(diameter_mm - 12.0) <= 0.1
    np.testing.assert_allclose(_centroid_mm(hole), (4.0, 0.0), atol=0.01)
    np.testing.assert_allclose(_centroid_mm(marker), (0.0, 13.0), atol=0.01)


def test_json_files_hold_the_nominal_values_and_input_leaks_no_truth(tmp_path: Path) -> None:
    make_washer(tmp_path)
    params = json.loads((tmp_path / "input" / "params.json").read_text(encoding="utf-8"))
    truth = json.loads((tmp_path / "truth" / "measurements.json").read_text(encoding="utf-8"))
    assert params == {"outerDiameterMm": 40.0, "thicknessMm": 3.0}
    assert truth == {
        "holeDiameterMm": 12.0,
        "holeCenterMm": [4.0, 0.0],
        "markerCenterMm": [0.0, 13.0],
    }
