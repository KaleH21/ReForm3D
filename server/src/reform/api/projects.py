from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response

from reform.api.jobs import Jobs
from reform.contracts.editing import MaskResult, RectifyRequest
from reform.contracts.preview import CameraRequest
from reform.contracts.projects import (
    CreateProject,
    Project,
    ProjectFilter,
    ProjectName,
    ProjectPage,
)
from reform.contracts.spec import DraftUpdate, Revision, SaveRevision, View
from reform.services.jobs.interactive import Interactive
from reform.services.projects import Projects

router = APIRouter(prefix="/projects")


@router.post("/{id}/tools/mask")
def inspect_mask(id: UUID, view: View, request: Request) -> MaskResult:
    worker: Interactive = request.app.state.interactive
    return worker.inspect(id, view)


@router.post("/{id}/tools/rectify")
def rectify(id: UUID, data: RectifyRequest, request: Request) -> MaskResult:
    worker: Interactive = request.app.state.interactive
    return worker.inspect(id, data.view.model_copy(update={"plane": data.plane, "edits": []}))


@router.post(
    "/{id}/preview", response_class=Response, responses={200: {"content": {"image/png": {}}}}
)
def preview(id: UUID, camera: CameraRequest, request: Request) -> Response:
    image = request.app.state.interactive.preview(id, camera)
    return Response(
        image,
        media_type="image/png",
        headers={"Cache-Control": "no-store", "X-Preview-Sequence": str(camera.sequence)},
    )


def projects(request: Request) -> Projects:
    service: Projects = request.app.state.projects
    return service


Service = Annotated[Projects, Depends(projects)]


@router.get("")
def search(service: Service, filters: Annotated[ProjectFilter, Query()]) -> ProjectPage:
    return service.search(filters)


@router.post("", status_code=201)
def create(service: Service, data: CreateProject) -> Project:
    return service.create(data)


@router.get("/{id}")
def detail(service: Service, id: UUID) -> Project:
    return service.get(id)


@router.patch("/{id}")
def rename(service: Service, id: UUID, data: ProjectName) -> Project:
    return service.rename(id, data.name)


@router.post("/{id}/duplicate", status_code=201)
def duplicate(service: Service, id: UUID) -> Project:
    return service.duplicate(id)


@router.delete("/{id}", status_code=204)
def delete(service: Jobs, id: UUID, confirm: Literal["true"]) -> None:
    service.delete(id)


@router.put("/{id}/draft")
def update(service: Service, id: UUID, data: DraftUpdate) -> Project:
    return service.update(id, data)


@router.get("/{id}/revisions")
def revisions(service: Service, id: UUID) -> list[Revision]:
    return service.revisions(id)


@router.post("/{id}/revisions")
def save(service: Service, id: UUID, data: SaveRevision) -> Revision:
    return service.commit(id, data)
