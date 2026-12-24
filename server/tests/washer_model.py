"""Vòng đệm dựng sẵn dùng chung cho các test."""

import numpy as np
from numpy.typing import NDArray

from make_washer import render_washer
from reform.geometry.extrude import extrude_regions
from reform.geometry.material import Material
from reform.geometry.mesh import FaceGroup, Mesh
from reform.geometry.region import ImagePlacement, model_from_image_region, with_image_uv
from reform.vision.contour import trace_regions
from reform.vision.mask import mask_by_contrast

PLACEMENT = ImagePlacement(mm_per_px=1 / 16, origin_px=(399.5, 399.5))


def build_washer(thickness_mm: float = 3.0) -> tuple[Mesh, dict[FaceGroup, Material]]:
    photo: NDArray[np.uint8] = render_washer()
    regions = [
        model_from_image_region(region, PLACEMENT)
        for region in trace_regions(mask_by_contrast(photo))
    ]
    mesh = with_image_uv(extrude_regions(regions, thickness_mm), PLACEMENT, (800, 800))
    materials = {
        FaceGroup.FRONT: Material((0, 0, 0), photo),
        FaceGroup.BACK: Material((0, 160, 0)),
        FaceGroup.SIDE: Material((0, 0, 200)),
    }
    return mesh, materials
