"""Bốn góc nhìn của vòng đệm, vẽ từ mesh thật với màu mặt trước lấy từ ảnh."""

import numpy as np
import pytest
from numpy.typing import NDArray

from make_washer import render_washer
from reform.geometry.extrude import extrude_regions
from reform.geometry.mesh import FaceGroup, Mesh
from reform.geometry.region import ImagePlacement, model_from_image_region, with_image_uv
from reform.render.camera import OrthographicCamera, fit_camera
from reform.render.raster import NO_TRIANGLE, Frame, Material, render
from reform.vision.contour import trace_regions
from reform.vision.mask import mask_by_contrast

SIZE_PX = 256
PLACEMENT = ImagePlacement(mm_per_px=1 / 16, origin_px=(399.5, 399.5))
Vector = tuple[float, float, float]


@pytest.fixture(scope="module")
def photo() -> NDArray[np.uint8]:
    return render_washer()


@pytest.fixture(scope="module")
def mesh(photo: NDArray[np.uint8]) -> Mesh:
    regions = [
        model_from_image_region(region, PLACEMENT)
        for region in trace_regions(mask_by_contrast(photo))
    ]
    return with_image_uv(extrude_regions(regions, 3.0), PLACEMENT, (800, 800))


def _view(
    mesh: Mesh, photo: NDArray[np.uint8], toward_eye: Vector, up: Vector, *, lit: bool = False
) -> tuple[Frame, OrthographicCamera]:
    materials = {
        FaceGroup.FRONT: Material((0, 0, 0), photo),
        FaceGroup.BACK: Material((0, 160, 0)),
        FaceGroup.SIDE: Material((0, 0, 200)),
    }
    camera = fit_camera(mesh.positions_mm, toward_eye, up, SIZE_PX)
    return render(mesh, materials, camera, lit=lit), camera


def _center_mm(mask: NDArray[np.bool_], camera: OrthographicCamera) -> tuple[float, float]:
    rows, columns = np.nonzero(mask)
    half = SIZE_PX / 2
    return (
        (columns.mean() + 0.5 - half) / camera.px_per_mm,
        (half - rows.mean() - 0.5) / camera.px_per_mm,
    )


def _red(frame: Frame) -> NDArray[np.bool_]:
    rgb = frame.rgb.astype(int)
    red: NDArray[np.bool_] = (rgb[..., 0] > 150) & (rgb[..., 1] < 90)
    return red


def _hole(frame: Frame, camera: OrthographicCamera) -> NDArray[np.bool_]:
    offsets = (np.arange(SIZE_PX) + 0.5 - SIZE_PX / 2) / camera.px_per_mm
    inside = np.hypot(offsets[np.newaxis, :], offsets[:, np.newaxis]) < 19
    hole: NDArray[np.bool_] = inside & (frame.triangle_ids == NO_TRIANGLE)
    return hole


def test_front_shows_marker_above_and_hole_to_the_right(
    mesh: Mesh, photo: NDArray[np.uint8]
) -> None:
    frame, camera = _view(mesh, photo, (0, 0, 1), (0, 1, 0))
    np.testing.assert_allclose(_center_mm(_red(frame), camera), (0, 13), atol=0.1)
    np.testing.assert_allclose(_center_mm(_hole(frame, camera), camera), (4, 0), atol=0.1)
    covered_mm2 = (frame.triangle_ids != NO_TRIANGLE).sum() / camera.px_per_mm**2
    assert covered_mm2 == pytest.approx(np.pi * (20**2 - 6**2), rel=0.01)


def test_back_mirrors_the_hole_and_hides_the_front_image(
    mesh: Mesh, photo: NDArray[np.uint8]
) -> None:
    frame, camera = _view(mesh, photo, (0, 0, -1), (0, 1, 0))
    np.testing.assert_allclose(_center_mm(_hole(frame, camera), camera), (-4, 0), atol=0.1)
    seen = frame.rgb[frame.triangle_ids != NO_TRIANGLE]
    assert (seen == (0, 160, 0)).all()


def test_edge_view_is_as_tall_as_the_thickness(mesh: Mesh, photo: NDArray[np.uint8]) -> None:
    frame, camera = _view(mesh, photo, (0, -1, 0), (0, 0, 1))
    rows, columns = np.nonzero(frame.triangle_ids != NO_TRIANGLE)
    assert np.ptp(rows) + 1 == pytest.approx(3 * camera.px_per_mm, abs=1)
    assert np.ptp(columns) + 1 == pytest.approx(40 * camera.px_per_mm, abs=1)
    assert (mesh.groups[frame.triangle_ids[rows, columns]] == FaceGroup.SIDE).all()


def test_oblique_view_shows_front_marker_and_inner_wall(
    mesh: Mesh, photo: NDArray[np.uint8]
) -> None:
    toward_eye = np.array([0.0, -1.0, 1.0]) / np.sqrt(2)
    frame, camera = _view(mesh, photo, (0, -1, 1), (0, 0, 1))
    marker = np.array([[0.0, 13.0, 0.0]])
    expected = camera.screen_from_model(marker)[0, :2]
    rows, columns = np.nonzero(_red(frame))
    np.testing.assert_allclose((columns.mean() + 0.5, rows.mean() + 0.5), expected, atol=0.5)

    ids = frame.triangle_ids[frame.triangle_ids != NO_TRIANGLE]
    assert set(mesh.groups[ids]) == {FaceGroup.FRONT, FaceGroup.SIDE}
    # Khối kín: mọi mặt nhìn thấy đều quay về phía mắt, nếu không z-buffer đã sai.
    a, b, c = (mesh.positions_mm[mesh.triangles[np.unique(ids), i]] for i in range(3))
    assert (np.cross(b - a, c - a) @ toward_eye > -1e-9).all()


def test_group_without_a_material_is_an_error(mesh: Mesh) -> None:
    camera = fit_camera(mesh.positions_mm, (0, 0, 1), (0, 1, 0), 16)
    with pytest.raises(KeyError):
        render(mesh, {FaceGroup.FRONT: Material((0, 0, 0))}, camera)


def test_lighting_darkens_slanted_faces_only_when_enabled(
    mesh: Mesh, photo: NDArray[np.uint8]
) -> None:
    plain, _ = _view(mesh, photo, (0, -1, 1), (0, 0, 1))
    lit, _ = _view(mesh, photo, (0, -1, 1), (0, 0, 1), lit=True)
    covered = plain.triangle_ids != NO_TRIANGLE
    assert (lit.rgb[covered] <= plain.rgb[covered]).all()
    assert lit.rgb[covered].sum() < plain.rgb[covered].sum()
    np.testing.assert_array_equal(lit.rgb[~covered], plain.rgb[~covered])
