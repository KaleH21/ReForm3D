import cv2
import numpy as np
from numpy.typing import NDArray
from shapely import Polygon

from reform.contracts.errors import ReformError
from reform.geometry.region import Region

# findContours đi qua tâm pixel biên, còn mép thật của vật cách tâm nửa pixel.
_EDGE_OFFSET_PX = 0.5
# Diện tích lệch số pixel quá mức này nghĩa là vùng quá mảnh để dò đúng.
_MAX_AREA_ERROR = 0.1


def trace_regions(mask: NDArray[np.bool_], tolerance_px: float = 0.5) -> list[Region]:
    """Dò mọi vùng cùng lỗ của nó, tọa độ pixel. Đảo trong lỗ thành vùng riêng.

    `tolerance_px` là độ lệch tối đa cho phép khi bỏ bớt điểm.
    """
    contours, hierarchy = cv2.findContours(
        mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE
    )
    if not contours:
        raise ReformError("NO_REGION_FOUND", field="views.mask")

    rings = [np.asarray(contour, dtype=np.float64).reshape(-1, 2) for contour in contours]
    parents = np.asarray(hierarchy).reshape(-1, 4)[:, 3]
    return [
        _region_at_pixel_edges(
            ring, [rings[child] for child in np.flatnonzero(parents == index)], tolerance_px
        )
        for index, ring in enumerate(rings)
        if parents[index] < 0
    ]


def _region_at_pixel_edges(
    outer: NDArray[np.float64], holes: list[NDArray[np.float64]], tolerance_px: float
) -> Region:
    if len(outer) < 3:
        raise _too_thin(outer)
    at_edges = Polygon(outer, holes).buffer(_EDGE_OFFSET_PX, join_style="mitre")
    shape = at_edges.simplify(tolerance_px)
    # Không để một lỗ hay một mảnh biến mất trong im lặng.
    if not isinstance(shape, Polygon) or shape.is_empty or len(shape.interiors) != len(holes):
        raise _too_thin(outer)
    pixels = _pixel_count(outer, holes)
    if abs(shape.area - pixels) > _MAX_AREA_ERROR * pixels:
        raise _too_thin(outer)
    return Region(
        outer=np.asarray(shape.exterior.coords)[:-1],
        holes=tuple(np.asarray(ring.coords)[:-1] for ring in shape.interiors),
    )


def _pixel_count(outer: NDArray[np.float64], holes: list[NDArray[np.float64]]) -> float:
    """Số pixel của vùng theo định lý Pick: A = I + B/2 - 1 với vòng đi qua tâm pixel."""
    count = Polygon(outer).area + len(outer) / 2 + 1
    for hole in holes:  # vòng lỗ đi qua pixel của vật nên chỉ trừ phần bên trong
        count -= Polygon(hole).area - len(hole) / 2 + 1
    return float(count)


def _too_thin(outer: NDArray[np.float64]) -> ReformError:
    return ReformError(
        "REGION_TOO_THIN", field="views.mask", details={"pointPx": outer[0].tolist()}
    )
