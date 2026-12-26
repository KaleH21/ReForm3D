from datetime import datetime
from pathlib import Path
from typing import Literal
from uuid import UUID

from reform.contracts.base import ContractModel

MAX_BYTES = 32 * 1024 * 1024
MAX_PIXELS = 40_000_000
Variant = Literal["original", "thumb", "oriented"]


class DecodeImage(ContractModel):
    folder: Path


class ImageInfo(ContractModel):
    format: Literal["JPEG", "PNG", "WEBP"]
    width_px: int
    height_px: int
    orientation: int


class Asset(ImageInfo):
    id: UUID
    project_id: UUID
    sha256: str
    size_bytes: int
    created_at: datetime
