from typing import Literal

from reform.contracts.base import ContractModel


class Health(ContractModel):
    status: Literal["ok"]
    version: str


class Capability(ContractModel):
    name: Literal["cad", "motion", "mvs", "blender"]
    available: bool
    reason: str


class Capabilities(ContractModel):
    read_only: bool
    max_bytes: int
    max_pixels: int
    engines: list[Capability]
