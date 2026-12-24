import numpy as np

from reform.geometry.region import Region, model_from_image_region


def test_image_region_is_flipped_scaled_and_centred() -> None:
    corner = np.array([[12.0, 5.0], [30.0, 5.0], [30.0, 40.0]])
    region = model_from_image_region(Region(corner, (corner + 1,)), 0.5, (10.0, 20.0))
    np.testing.assert_allclose(region.outer, [[1.0, 7.5], [10.0, 7.5], [10.0, -10.0]])
    np.testing.assert_allclose(region.holes[0], region.outer + np.array([0.5, -0.5]))
