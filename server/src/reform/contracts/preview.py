from typing import Literal
from uuid import UUID

from pydantic import Field, FiniteFloat

from reform.contracts.base import ContractModel
from reform.contracts.editing import MaskResult
from reform.contracts.jobs import BuildInput


class CameraRequest(ContractModel):
    draft_version: int = Field(ge=0)
    client_id: UUID
    sequence: int = Field(ge=0)
    size_px: Literal[256, 512] = 512
    yaw_deg: FiniteFloat = 0
    pitch_deg: FiniteFloat = 0
    zoom: FiniteFloat = Field(default=1, ge=0.25, le=4)
    wireframe: bool = False


class PreviewInput(ContractModel):
    build: BuildInput
    camera: CameraRequest


class PreviewOutput(ContractModel):
    mask: MaskResult | None = None
    png: str | None = None
    error: str | None = None
