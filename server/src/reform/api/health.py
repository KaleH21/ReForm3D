from importlib.metadata import version

from fastapi import APIRouter, Request

from reform.contracts.assets import MAX_BYTES, MAX_PIXELS
from reform.contracts.health import Capabilities, Capability, Health

router = APIRouter()


@router.get("/health")
def read_health() -> Health:
    return Health(status="ok", version=version("reform"))


@router.get("/capabilities")
def capabilities(request: Request) -> Capabilities:
    return Capabilities(
        read_only=request.app.state.projects.read_only,
        max_bytes=MAX_BYTES,
        max_pixels=MAX_PIXELS,
        engines=[
            Capability(name=name, available=False, reason="Chưa tích hợp gói này vào ứng dụng.")
            for name in ("cad", "motion", "mvs", "blender")
        ],
    )
