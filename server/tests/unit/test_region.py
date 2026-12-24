import numpy as np

from reform.geometry.extrude import extrude_regions
from reform.geometry.region import ImagePlacement, Region, model_from_image_region, with_image_uv


def test_image_region_is_flipped_scaled_and_centred() -> None:
    corner = np.array([[12.0, 5.0], [30.0, 5.0], [30.0, 40.0]])
    region = model_from_image_region(
        Region(corner, (corner + 1,)), ImagePlacement(0.5, (10.0, 20.0))
    )
    np.testing.assert_allclose(region.outer, [[1.0, 7.5], [10.0, 7.5], [10.0, -10.0]])
    np.testing.assert_allclose(region.holes[0], region.outer + np.array([0.5, -0.5]))


def test_uv_points_back_at_the_source_pixel() -> None:
    placement = ImagePlacement(0.5, (10.0, 20.0))
    square_px = np.array([[-0.5, -0.5], [39.5, -0.5], [39.5, 79.5], [-0.5, 79.5]])
    region = model_from_image_region(Region(square_px), placement)
    uv = with_image_uv(extrude_regions([region], 1.0), placement, (40, 80)).uv
    assert uv is not None
    corners = {(round(u, 9), round(v, 9)) for u, v in uv.tolist()}
    assert corners == {(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)}
