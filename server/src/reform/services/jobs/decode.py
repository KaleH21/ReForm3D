import subprocess
import sys
from pathlib import Path
from threading import Semaphore

from reform.contracts.assets import DecodeImage, ImageInfo
from reform.contracts.errors import ReformError

_SLOT = Semaphore(1)


def decode_image(folder: Path) -> ImageInfo:
    with _SLOT:
        try:
            result = subprocess.run(
                [sys.executable, "-m", "reform.worker.image"],
                input=DecodeImage(folder=folder).model_dump_json().encode(),
                capture_output=True,
                timeout=45,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            raise ReformError("DECODE_FAILED") from None
    if result.returncode:
        raise ReformError(
            {1: "FORMAT_NOT_SUPPORTED", 2: "IMAGE_TOO_MANY_PIXELS", 3: "DISK_ALMOST_FULL"}.get(
                result.returncode, "DECODE_FAILED"
            )
        )
    return ImageInfo.model_validate_json(result.stdout)
