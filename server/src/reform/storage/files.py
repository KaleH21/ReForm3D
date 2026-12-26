import shutil
from pathlib import Path
from uuid import UUID

from reform.contracts.errors import ReformError


def safe_child(parent: Path, name: str) -> Path:
    path = parent / name
    if path.is_symlink() or path.is_junction() or path.resolve().parent != parent:
        raise ReformError("STORAGE_UNAVAILABLE")
    return path


class Files:
    def __init__(self, root: Path):
        self.root = root

    def project(self, key: UUID) -> Path:
        return safe_child(safe_child(self.root, "projects"), str(key))

    def size(self, key: UUID) -> int:
        return sum(
            p.stat().st_size
            for p in self.project(key).rglob("*")
            if p.is_file() and not p.is_symlink()
        )

    def create(self, key: UUID, source: UUID | None, mapping: dict[UUID, UUID]) -> None:
        target = self.project(key)
        target.mkdir(parents=True)
        try:
            self.populate(target, source, mapping)
        except (OSError, ReformError):
            shutil.rmtree(target)
            raise

    def populate(self, target: Path, source: UUID | None, mapping: dict[UUID, UUID]) -> None:
        names = {str(k): str(v) for k, v in mapping.items()}
        for name in ("sources", "masks", "artifacts", "tmp"):
            dest = target / name
            dest.mkdir()
            if source and name in ("sources", "masks"):
                folder = safe_child(self.project(source), name)
                for item in folder.iterdir():
                    if not item.is_file() or item.is_symlink():
                        raise ReformError("STORAGE_UNAVAILABLE")
                    name_out = (
                        names.get(item.stem, item.stem) + item.suffix
                        if name == "sources"
                        else item.name
                    )
                    shutil.copyfile(item, dest / name_out)

    def remove(self, key: UUID) -> None:
        for folder in ("projects", "cache"):
            path = safe_child(safe_child(self.root, folder), str(key))
            if path.exists():
                shutil.rmtree(path)
