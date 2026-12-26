from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import RLock
from uuid import UUID

from reform.contracts.projects import CreateProject, Project, ProjectFilter, ProjectPage
from reform.contracts.spec import DraftUpdate, Revision, SaveRevision
from reform.services.images import Images
from reform.storage.database import Database
from reform.storage.projects import ProjectStore
from reform.storage.recovery import exclusive, recover


class Projects:
    @property
    def read_only(self) -> bool:
        return self.store.database.read_only

    def __init__(self, root: Path, *, writable: bool = True):
        self.lock = RLock()
        self.store = ProjectStore(Database(root, writable=writable))
        self.store.retry_deletions()
        self.images = Images(self.store, self.lock)

    @staticmethod
    @contextmanager
    def open_workspace(root: Path) -> Iterator["Projects"]:
        with exclusive(root) as writable:
            projects = Projects(root, writable=writable)
            recover(projects.store.database)
            yield projects

    def update(self, key: UUID, data: DraftUpdate) -> Project:
        with self.lock:
            return self.store.update(key, data)

    def revisions(self, key: UUID) -> list[Revision]:
        with self.lock:
            return self.store.revisions(key)

    def commit(self, key: UUID, data: SaveRevision) -> Revision:
        with self.lock:
            return self.store.commit(key, data)

    def search(self, filters: ProjectFilter) -> ProjectPage:
        with self.lock:
            return self.store.search(filters)

    def get(self, key: UUID) -> Project:
        with self.lock:
            return self.store.get(key)

    def create(self, data: CreateProject) -> Project:
        with self.lock:
            return self.store.create(data)

    def duplicate(self, key: UUID) -> Project:
        with self.lock:
            source = self.store.get(key)
            name = source.name[:148].rstrip() + " (bản sao)"
            return self.store.create(CreateProject(name=name, kind=source.kind), source)

    def rename(self, key: UUID, name: str) -> Project:
        with self.lock:
            return self.store.rename(key, name)

    def delete(self, key: UUID) -> None:
        with self.lock:
            self.store.delete(key)
