import hashlib
import tempfile
from collections.abc import AsyncIterator
from pathlib import Path
from threading import RLock
from uuid import UUID

from starlette.concurrency import run_in_threadpool

from reform.contracts.assets import MAX_BYTES, Asset, Variant
from reform.contracts.errors import ReformError
from reform.services.jobs.decode import decode_image
from reform.storage.assets import content, publish
from reform.storage.database import check_space
from reform.storage.projects import ProjectStore, now


class Images:
    def __init__(self, store: ProjectStore, lock: RLock):
        self.store = store
        self.lock = lock

    def read(self, asset: UUID, variant: Variant) -> tuple[Path, str]:
        with self.lock:
            return content(self.store.database, asset, variant)

    def prepare(self, key: UUID, consent: bool) -> Path:
        with self.lock:
            db = self.store.database
            if db.read_only:
                raise ReformError("STORAGE_READ_ONLY")
            if self.store.get(key).kind == "character" and not consent:
                raise ReformError("CONSENT_REQUIRED")
            check_space(db.root)
            return db.root

    async def upload(self, key: UUID, chunks: AsyncIterator[bytes], consent: bool) -> Asset:
        root = await run_in_threadpool(self.prepare, key, consent)
        digest = hashlib.sha256()
        size = 0
        try:
            with tempfile.TemporaryDirectory(dir=root, prefix="import-") as name:
                folder = Path(name)
                with (folder / "original").open("xb") as output:
                    async for chunk in chunks:
                        size += len(chunk)
                        if size > MAX_BYTES:
                            raise ReformError("FILE_TOO_LARGE")
                        digest.update(chunk)
                        await run_in_threadpool(output.write, chunk)
                return await run_in_threadpool(
                    self.finish, key, folder, digest.hexdigest(), consent
                )
        except OSError as exc:
            raise ReformError(
                "DISK_ALMOST_FULL" if exc.errno == 28 else "STORAGE_UNAVAILABLE"
            ) from None

    def finish(self, key: UUID, folder: Path, digest: str, consent: bool) -> Asset:
        info = decode_image(folder)
        with self.lock:
            return publish(self.store.database, key, folder, info, digest, consent, now())
