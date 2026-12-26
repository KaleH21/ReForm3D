import base64
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from reform.contracts.editing import EditInput, MaskResult
from reform.contracts.errors import ReformError
from reform.contracts.spec import View
from reform.vision.contour import trace_regions
from reform.vision.editing import Edited, Pixels, edit_image, overlay, quality


def load_image(path: Path, view: View) -> Edited:
    with Image.open(path) as source:
        return edit_image(np.asarray(source.convert("RGBA"), dtype=np.uint8), view)


def png(pixels: Pixels) -> str:
    image = Image.fromarray(pixels)
    image.thumbnail((1600, 1600))
    buf = BytesIO()
    image.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def inspect_mask(data: EditInput) -> MaskResult:
    image = load_image(data.source, data.view)
    h, w = image.mask.shape
    issue = None
    try:
        regions = trace_regions(image.mask)
    except ReformError as error:
        regions = []
        issue = error.text.message
    sharpness, highlights = quality(image.rgba)
    matrix = image.image_from_oriented
    return MaskResult(
        width_px=w,
        height_px=h,
        source_width_px=image.source_size_px[0],
        source_height_px=image.source_size_px[1],
        image_from_oriented=matrix.ravel().tolist(),
        oriented_from_image=np.linalg.inv(matrix).ravel().tolist(),
        photo_png=png(image.rgba),
        mask_png=png(overlay(image.mask)),
        regions=len(regions),
        holes=sum(len(r.holes) for r in regions),
        issue=issue,
        sharpness=sharpness,
        highlights_percent=highlights,
    )
