import base64
import os
import subprocess
import sys
import time
from collections import OrderedDict
from contextlib import ExitStack
from threading import Lock, Timer
from uuid import UUID

from reform.contracts.editing import EditInput, MaskResult
from reform.contracts.errors import ReformError
from reform.contracts.jobs import BuildInput
from reform.contracts.preview import CameraRequest, PreviewInput, PreviewOutput
from reform.contracts.spec import View
from reform.services.jobs.process_tree import process_tree
from reform.services.projects import Projects
from reform.storage.assets import content

TIMEOUT_S = 15


class Interactive:
    def __init__(self, projects: Projects):
        self.projects = projects
        self.stack = ExitStack()
        self.child: subprocess.Popen[bytes] | None = None
        self.latest: OrderedDict[tuple[UUID, UUID], int] = OrderedDict()
        self.lock = Lock()

    def close(self) -> None:
        self.stack.close()
        self.child = None

    def start(self) -> subprocess.Popen[bytes]:
        if self.child is None or self.child.poll() is not None:
            self.close()
            child = self.stack.enter_context(
                subprocess.Popen(
                    [sys.executable, "-m", "reform.worker.preview"],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    start_new_session=sys.platform != "win32",
                    env={
                        **os.environ,
                        "OMP_NUM_THREADS": "1",
                        "OPENBLAS_NUM_THREADS": "1",
                        "OPENCV_FOR_THREADS_NUM": "1",
                    },
                )
            )
            self.stack.enter_context(process_tree(child))
            self.child = child
        return self.child

    def send(self, request: PreviewInput | EditInput, timeout: float) -> PreviewOutput:
        child = self.start()
        assert child.stdin and child.stdout
        timer = Timer(timeout, child.kill)
        timer.start()
        try:
            child.stdin.write(request.model_dump_json().encode() + b"\n")
            child.stdin.flush()
            response = child.stdout.readline()
        except OSError:
            self.close()
            raise ReformError("PREVIEW_TIMEOUT") from None
        finally:
            timer.cancel()
        if not response:
            self.close()
            raise ReformError("PREVIEW_TIMEOUT")
        result = PreviewOutput.model_validate_json(response)
        if result.error:
            raise ReformError(result.error)
        return result

    def inspect(self, key: UUID, view: View) -> MaskResult:
        with self.projects.lock:
            project = self.projects.get(key)
            if view.role == "check" or any(
                item.role == "check" and item.asset_id == view.asset_id
                for item in project.draft.views
            ):
                raise ReformError("VALIDATION_FAILED", "role")
            source, _ = content(self.projects.store.database, view.asset_id, "oriented")
            if source.parent.parent != self.projects.store.files.project(key):
                raise ReformError("NOT_FOUND")
        if not self.lock.acquire(timeout=TIMEOUT_S):
            raise ReformError("PREVIEW_TIMEOUT")
        try:
            result = self.send(EditInput(source=source, view=view), TIMEOUT_S)
            if result.mask is None:
                raise ReformError("BUILD_FAILED")
            return result.mask
        finally:
            self.lock.release()

    def inputs(self, key: UUID, camera: CameraRequest) -> PreviewInput:
        project = self.projects.get(key)
        if project.draft_version != camera.draft_version:
            raise ReformError("DRAFT_CONFLICT")
        spec = project.draft
        views = [v for v in spec.views if v.role == "build"]
        if len(views) != 1 or spec.recipe.kind != "object" or spec.recipe.method != "extrude":
            raise ReformError("VALIDATION_FAILED", "spec")
        source, _ = content(self.projects.store.database, views[0].asset_id, "oriented")
        back = spec.back_texture()
        rear = content(self.projects.store.database, back.asset_id, "oriented")[0] if back else None
        return PreviewInput(
            camera=camera,
            build=BuildInput(spec=spec, source=source, folder=source.parent, back_source=rear),
        )

    def preview(self, key: UUID, camera: CameraRequest) -> bytes:
        slot = (key, camera.client_id)
        deadline = time.monotonic() + TIMEOUT_S
        with self.projects.lock:
            if camera.sequence <= self.latest.get(slot, -1):
                raise ReformError("PREVIEW_SUPERSEDED")
            request = self.inputs(key, camera)
            self.latest[slot] = camera.sequence
            self.latest.move_to_end(slot)
            if len(self.latest) > 256:
                self.latest.popitem(last=False)
        if not self.lock.acquire(timeout=max(0, deadline - time.monotonic())):
            raise ReformError("PREVIEW_TIMEOUT")
        try:
            if self.latest.get(slot) != camera.sequence:
                raise ReformError("PREVIEW_SUPERSEDED")
            output = self.send(request, deadline - time.monotonic())
            if not output.png:
                raise ReformError("BUILD_FAILED")
            image = base64.b64decode(output.png)
            with self.projects.lock:
                if self.latest.get(slot) != camera.sequence:
                    raise ReformError("PREVIEW_SUPERSEDED")
                if self.projects.get(key).draft_version != camera.draft_version:
                    raise ReformError("DRAFT_CONFLICT")
            return image
        finally:
            self.lock.release()
