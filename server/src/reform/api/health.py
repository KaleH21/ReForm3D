from importlib.metadata import version

from fastapi import APIRouter

from reform.contracts.health import Health

router = APIRouter()


@router.get("/health")
def read_health() -> Health:
    return Health(status="ok", version=version("reform"))
