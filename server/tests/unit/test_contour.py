import numpy as np
import pytest
from shapely import Polygon

from reform.contracts.errors import ReformError
from reform.vision.contour import trace_regions
from reform.vision.mask import mask_by_contrast


def test_rectangle_is_traced_at_pixel_edges() -> None:
    mask = np.zeros((20, 30), dtype=np.bool_)
    mask[5:15, 4:24] = True  # rộng 20, cao 10
    mask[8:12, 10:13] = False  # rộng 3, cao 4
    (region,) = trace_regions(mask)
    assert Polygon(region.outer).bounds == (3.5, 4.5, 23.5, 14.5)
    assert Polygon(region.holes[0]).bounds == (9.5, 7.5, 12.5, 11.5)


def test_logo_keeps_two_islands_and_one_hole() -> None:
    mask = np.zeros((60, 60), dtype=np.bool_)
    mask[5:45, 5:45] = True
    mask[15:35, 15:35] = False
    mask[22:28, 22:28] = True  # đảo trong lỗ
    mask[50:56, 50:56] = True  # vùng rời
    assert sorted(len(region.holes) for region in trace_regions(mask)) == [0, 0, 1]


def test_single_pixel_hole_is_not_filled() -> None:
    mask = np.ones((9, 9), dtype=np.bool_)
    mask[4, 4] = False
    (region,) = trace_regions(mask)
    assert len(region.holes) == 1


@pytest.mark.parametrize(
    ("rows", "code"),
    [(slice(0, 0), "NO_REGION_FOUND"), (slice(4, 5), "REGION_TOO_THIN")],
    ids=["empty", "one-pixel line"],
)
def test_unusable_masks_are_reported(rows: slice, code: str) -> None:
    mask = np.zeros((10, 10), dtype=np.bool_)
    mask[rows, 2:8] = True
    with pytest.raises(ReformError) as error:
        trace_regions(mask)
    assert error.value.code == code


def test_one_pixel_tail_is_kept() -> None:
    mask = np.zeros((20, 40), dtype=np.bool_)
    mask[5:10, 5:10] = True
    mask[7, 10:35] = True
    (region,) = trace_regions(mask)
    assert region.outer[:, 0].max() == pytest.approx(34.5, abs=0.5)
    assert Polygon(region.outer).area == pytest.approx(mask.sum(), rel=0.05)


@pytest.mark.parametrize(("background", "body"), [(240, 30), (20, 200)])
def test_mask_finds_the_object_on_light_and_dark_backgrounds(background: int, body: int) -> None:
    rgb = np.full((20, 20, 3), background, dtype=np.uint8)
    rgb[5:10, 5:12] = body
    mask = mask_by_contrast(rgb)
    assert mask.sum() == 35
    assert mask[5:10, 5:12].all()
