from uuid import UUID

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse

from reform.api.projects import Service
from reform.contracts.assets import Asset, Variant

router = APIRouter()


@router.post(
    "/projects/{id}/assets",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/octet-stream": {"schema": {"type": "string", "format": "binary"}}
            },
        }
    },
)
async def upload(service: Service, id: UUID, request: Request, consent: bool = False) -> Asset:
    return await service.images.upload(id, request.stream(), consent)


@router.get("/assets/{id}/content", response_class=FileResponse)
def content(service: Service, id: UUID, variant: Variant = "oriented") -> FileResponse:
    path, mime = service.images.read(id, variant)
    return FileResponse(
        path,
        media_type=mime,
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )
