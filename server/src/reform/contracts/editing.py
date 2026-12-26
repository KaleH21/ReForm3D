from pathlib import Path

from reform.contracts.base import ContractModel
from reform.contracts.spec import Plane, View


class RectifyRequest(ContractModel):
    view: View
    plane: Plane


class EditInput(ContractModel):
    source: Path
    view: View


class MaskResult(ContractModel):
    width_px: int
    height_px: int
    source_width_px: int
    source_height_px: int
    image_from_oriented: list[float]
    oriented_from_image: list[float]
    photo_png: str
    mask_png: str
    regions: int
    holes: int
    issue: str | None
    sharpness: float
    highlights_percent: float
