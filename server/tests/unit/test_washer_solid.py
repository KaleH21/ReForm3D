"""Từ ảnh vòng đệm đến khối đùn, so với số đo chuẩn không đưa cho thuật toán."""

import json
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from PIL import Image
from test_extrude import assert_closed, euler_characteristic, signed_volume_mm3

from make_washer import make_washer
from reform.geometry.extrude import extrude_regions
from reform.geometry.mesh import Mesh
from reform.geometry.region import ImagePlacement, Region, model_from_image_region
from reform.vision.contour import trace_regions
from reform.vision.mask import mask_by_contrast


@pytest.fixture(scope="module")
def fixture_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("washer")
    make_washer(path)
    return path


@pytest.fixture(scope="module")
def region(fixture_dir: Path) -> Region:
    params = json.loads((fixture_dir / "input" / "params.json").read_text(encoding="utf-8"))
    rgb = np.asarray(Image.open(fixture_dir / "input" / "washer.png").convert("RGB"))
    (region_px,) = trace_regions(mask_by_contrast(rgb))
    low, high = region_px.outer.min(axis=0), region_px.outer.max(axis=0)
    center = (low + high) / 2
    return model_from_image_region(
        region_px,
        ImagePlacement(params["outerDiameterMm"] / (high[0] - low[0]), (center[0], center[1])),
    )


def _surfaces_crossed_along_z(mesh: Mesh, x_mm: float, y_mm: float) -> int:
    corners: NDArray[np.float64] = mesh.positions_mm[mesh.triangles][:, :, :2] - (x_mm, y_mm)
    following = np.roll(corners, -1, axis=1)
    side = corners[..., 0] * following[..., 1] - corners[..., 1] * following[..., 0]
    return int((np.all(side > 0, axis=1) | np.all(side < 0, axis=1)).sum())


def test_hole_matches_the_check_measurements(fixture_dir: Path, region: Region) -> None:
    truth = json.loads((fixture_dir / "truth" / "measurements.json").read_text(encoding="utf-8"))
    (hole,) = region.holes
    size_mm = hole.max(axis=0) - hole.min(axis=0)
    center_mm = (hole.max(axis=0) + hole.min(axis=0)) / 2
    # Dưới 1% từng kích thước (BR-07).
    assert np.all(np.abs(size_mm - truth["holeDiameterMm"]) < 0.01 * truth["holeDiameterMm"])
    np.testing.assert_allclose(center_mm, truth["holeCenterMm"], atol=0.04)


def test_washer_is_closed_with_one_open_hole(region: Region) -> None:
    mesh = extrude_regions([region], 3.0)
    assert_closed(mesh)
    assert euler_characteristic(mesh) == 0
    assert signed_volume_mm3(mesh) == pytest.approx(np.pi * (20**2 - 6**2) * 3, rel=0.01)
    assert _surfaces_crossed_along_z(mesh, 4.013, 0.017) == 0
    assert _surfaces_crossed_along_z(mesh, -8.013, 0.017) == 2


def test_thickness_changes_only_the_thickness_axis(region: Region) -> None:
    thin, thick = extrude_regions([region], 3.0), extrude_regions([region], 6.0)
    np.testing.assert_array_equal(thin.triangles, thick.triangles)
    np.testing.assert_array_equal(thin.positions_mm[:, :2], thick.positions_mm[:, :2])
    np.testing.assert_array_equal(thin.positions_mm[:, 2] * 2, thick.positions_mm[:, 2])
    assert np.ptp(thick.positions_mm[:, 2]) == 6.0
