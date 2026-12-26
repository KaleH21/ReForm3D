"""Kiểm tra tọa độ và lệnh chỉnh mặt nạ độc lập với API."""

from uuid import uuid4

import numpy as np
import pytest
from pydantic import ValidationError

from reform.contracts.errors import ReformError
from reform.contracts.spec import MaskEdit, Plane, Scale, View
from reform.vision.editing import edit_image


def test_alpha_and_manual_selection_preserve_source() -> None:
    pixels = np.zeros((60, 100, 4), np.uint8)
    pixels[5:55, 10:90, 3] = 255
    original = pixels.copy()
    view = View(asset_id=uuid4(), side="front", role="build")
    mask = edit_image(pixels, view).mask
    assert mask.sum() == 4000
    view = view.model_copy(
        update={
            "edits": [
                MaskEdit(action="cut", points=[(35, 20), (65, 20), (65, 40), (35, 40)]),
                MaskEdit(action="keep", points=[(50, 30)], radius_px=3),
            ]
        }
    )
    edited = edit_image(pixels, view).mask
    assert edited[30, 50] and not edited[30, 44]
    view.edits.append(MaskEdit(action="fill", points=[(44, 30)]))
    np.testing.assert_array_equal(edit_image(pixels, view).mask, mask)
    view.edits.append(MaskEdit(action="invert"))
    np.testing.assert_array_equal(edit_image(pixels, view).mask, ~mask)
    np.testing.assert_array_equal(pixels, original)


def test_rotation_crop_rectification_preserve_pixel_centers() -> None:
    pixels = np.zeros((120, 160, 4), np.uint8)
    view = View(
        asset_id=uuid4(),
        side="front",
        role="build",
        rotation_deg=90,
        crop=(3, 5, 110, 145),
        plane=Plane(points=((10, 20), (100, 14), (90, 134), (15, 122)), aspect=0.75),
    )
    result = edit_image(pixels, view)
    corner = result.image_from_oriented @ [25, 106, 1]
    np.testing.assert_allclose(corner[:2] / corner[2], (0, 0), atol=1e-6)
    points = np.array([[17.25, 18.625, 1], [58.154, 72.39, 1], [71.2, 33.25, 1]]).T
    transformed = result.image_from_oriented @ points
    recovered = np.linalg.inv(result.image_from_oriented) @ (transformed / transformed[2])
    np.testing.assert_allclose(recovered / recovered[2], points, atol=1e-8)


def test_bad_crop_and_short_reference_are_rejected() -> None:
    with pytest.raises(ValidationError):
        Scale(mode="metric", segment=((2, 3), (3, 3)), length_mm=2, mm_per_px=2)
    with pytest.raises(ReformError):
        edit_image(
            np.zeros((20, 20, 4), np.uint8),
            View(asset_id=uuid4(), side="front", role="build", crop=(-1, 0, 10, 10)),
        )
