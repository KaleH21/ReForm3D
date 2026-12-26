import os
import secrets
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version
from pathlib import Path

from fastapi import FastAPI

from reform.api import assets, health, jobs, projects, session
from reform.services.jobs.interactive import Interactive
from reform.services.jobs.queue import Queue
from reform.services.projects import Projects


def create_app(root: Path, code: str) -> FastAPI:
    @asynccontextmanager
    async def lifespan(instance: FastAPI) -> AsyncIterator[None]:
        with Projects.open_workspace(root) as workspace:
            instance.state.projects = workspace
            queue = Queue(workspace)
            instance.state.queue = queue
            interactive = Interactive(workspace)
            instance.state.interactive = interactive
            try:
                yield
            finally:
                queue.close()
                interactive.close()

    instance = FastAPI(
        title="ReForm 3D",
        version=version("reform"),
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=lifespan,
    )
    session.protect(instance, code)
    instance.include_router(health.router, prefix="/api/v1")
    instance.include_router(projects.router, prefix="/api/v1")
    instance.include_router(assets.router, prefix="/api/v1")
    instance.include_router(jobs.router, prefix="/api/v1")
    return instance


DATA_ROOT = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share")) / "ReForm3D"
app = create_app(DATA_ROOT, secrets.token_urlsafe())


def development() -> FastAPI:
    code = secrets.token_urlsafe()
    sys.stdout.write(f"http://127.0.0.1:5273/session?code={code}\n")
    sys.stdout.flush()
    return create_app(DATA_ROOT, code)
