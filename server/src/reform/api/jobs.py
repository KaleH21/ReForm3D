import asyncio
from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from starlette.concurrency import run_in_threadpool

from reform.contracts.jobs import FINAL, Artifact, Job, JobRequest
from reform.services.jobs.queue import Queue

router = APIRouter()


def queue(request: Request) -> Queue:
    service: Queue = request.app.state.queue
    return service


Jobs = Annotated[Queue, Depends(queue)]


@router.post("/projects/{id}/jobs", status_code=202, responses={200: {"model": Job}})
def enqueue(service: Jobs, id: UUID, data: JobRequest, response: Response) -> Job:
    job, new = service.enqueue(id, data)
    response.status_code = 202 if new else 200
    return job


@router.get("/jobs")
def jobs(service: Jobs) -> list[Job]:
    return service.store.list_jobs()


@router.get("/jobs/{id}")
def get_job(service: Jobs, id: UUID) -> Job:
    return service.store.get(id)


@router.post("/jobs/{id}/cancel")
def cancel(service: Jobs, id: UUID) -> Job:
    return service.store.cancel(id)


@router.post("/jobs/{id}/retry", status_code=202, responses={200: {"model": Job}})
def retry(service: Jobs, id: UUID, response: Response) -> Job:
    job, new = service.retry(id)
    response.status_code = 202 if new else 200
    return job


@router.get("/jobs/{id}/events", response_class=StreamingResponse)
def events(
    service: Jobs, id: UUID, last_event_id: Annotated[int, Header(ge=0)] = 0
) -> StreamingResponse:
    service.store.get(id)

    async def stream() -> AsyncIterator[str]:
        cursor = last_event_id
        while not service.stop.is_set():
            status = (await run_in_threadpool(service.store.get, id)).status
            batch = await run_in_threadpool(service.store.events, id, cursor)
            for event in batch:
                yield f"id: {event.seq}\ndata: {event.model_dump_json(by_alias=True)}\n\n"
                cursor = event.seq
            if status in FINAL:
                return
            await asyncio.sleep(0.15)

    return StreamingResponse(
        stream(), media_type="text/event-stream", headers={"Cache-Control": "no-store"}
    )


@router.get("/artifacts/{id}")
def artifact(service: Jobs, id: UUID) -> Artifact:
    return service.artifacts.get(id)


@router.get("/artifacts/{id}/content")
def download(service: Jobs, id: UUID) -> FileResponse:
    return FileResponse(
        service.artifacts.content(id), media_type="model/gltf-binary", filename="model.glb"
    )
