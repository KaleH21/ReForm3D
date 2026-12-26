import os
import shutil
import subprocess
import sys
import time
from threading import Event, Thread
from uuid import UUID

from pydantic import ValidationError

from reform.contracts.errors import ERROR_TEXTS, ReformError
from reform.contracts.jobs import FINAL, BuildInput, BuildResult, Job, JobRequest
from reform.services.jobs.process_tree import process_tree
from reform.services.projects import Projects
from reform.storage.artifacts import Artifacts
from reform.storage.jobs import QueueStore


class Queue:
    def __init__(self, projects: Projects):
        self.projects = projects
        self.store = QueueStore(projects.store.database)
        self.artifacts = Artifacts(projects.store.database)
        self.wake = Event()
        self.stop = Event()
        self.thread = Thread(target=self.loop, daemon=True)
        if not self.store.database.read_only:
            self.thread.start()
            self.wake.set()

    def close(self) -> None:
        self.stop.set()
        self.wake.set()
        if self.thread.is_alive():
            self.thread.join(timeout=10)

    def enqueue(
        self, project: UUID, data: JobRequest, retry: Job | None = None
    ) -> tuple[Job, bool]:
        with self.projects.lock:
            result = self.store.enqueue(project, data, retry)
            self.wake.set()
            return result

    def retry(self, key: UUID) -> tuple[Job, bool]:
        job = self.store.get(key)
        if job.status not in ("failed", "cancelled", "interrupted"):
            raise ReformError("JOB_NOT_CANCELLABLE")
        req = JobRequest(type=job.type, revision_id=job.revision_id)
        return self.enqueue(job.project_id, req, job)

    def delete(self, key: UUID) -> None:
        with self.projects.lock:
            for job in self.store.list_jobs():
                if job.project_id == key and job.status not in FINAL:
                    self.store.cancel(job.id)
            deadline = time.monotonic() + 8
            while any(
                j.project_id == key and j.status not in FINAL for j in self.store.list_jobs()
            ):
                if time.monotonic() > deadline:
                    raise ReformError("JOB_NOT_CANCELLABLE")
                time.sleep(0.05)
            self.projects.delete(key)

    def loop(self) -> None:
        while not self.stop.is_set():
            self.wake.wait()
            self.wake.clear()
            while not self.stop.is_set():
                job = self.store.claim()
                if not job:
                    break
                self.run(job)

    def run(self, job: Job) -> None:
        data = None
        try:
            data = self.artifacts.prepare(job)
            result = self.execute(job, data)
            self.store.validating(job.id)
            self.artifacts.publish(job, data.folder, result)
        except ReformError as error:
            self.store.fail(job.id, error)
        except (OSError, subprocess.SubprocessError, ValidationError):
            self.store.fail(job.id, ReformError("BUILD_FAILED"))
        finally:
            if data and data.folder.exists():
                shutil.rmtree(data.folder, ignore_errors=True)

    def execute(self, job: Job, data: BuildInput) -> BuildResult:
        env = {
            **os.environ,
            "OPENBLAS_NUM_THREADS": "1",
            "OMP_NUM_THREADS": "1",
            "OPENCV_FOR_THREADS_NUM": "1",
        }
        with (
            subprocess.Popen(
                [sys.executable, "-m", "reform.worker.build"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                start_new_session=sys.platform != "win32",
                stderr=subprocess.DEVNULL,
                env=env,
            ) as child,
            process_tree(child),
        ):
            assert child.stdin and child.stdout
            child.stdin.write(data.model_dump_json().encode())
            child.stdin.close()
            self.monitor(child, job.id, data)
            output = child.stdout.read()
            if child.returncode:
                code = output.decode(errors="replace")
                raise ReformError(code if code in ERROR_TEXTS else "BUILD_FAILED")
            return BuildResult.model_validate_json(output)

    def monitor(self, child: subprocess.Popen[bytes], key: UUID, data: BuildInput) -> None:
        deadline = time.monotonic() + 600
        validating = False
        cancelling = False
        while child.poll() is None:
            if self.stop.is_set() or time.monotonic() >= deadline:
                raise ReformError("BUILD_FAILED")
            if not cancelling and self.store.get(key).status == "cancelling":
                cancelling = True
                (data.folder / "cancel").touch()
                deadline = time.monotonic() + 1
            if not validating and (data.folder / "validating").exists():
                validating = True
                self.store.validating(key)
            time.sleep(0.05)
