"""Giải mã một ảnh tĩnh. Không mở cơ sở dữ liệu."""

import sys
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from reform.contracts.assets import MAX_PIXELS, DecodeImage, ImageInfo


def decode(folder: Path) -> int:
    try:
        with Image.open(folder / "original", formats=("JPEG", "PNG", "WEBP")) as image:
            if image.width * image.height > MAX_PIXELS:
                return 2
            if getattr(image, "n_frames", 1) != 1:
                return 1
            orientation = image.getexif().get(274, 1)
            if orientation not in range(1, 9):
                return 1
            pixels = ImageOps.exif_transpose(image).convert("RGBA")
            pixels.info.clear()
            pixels.save(folder / "oriented", format="PNG")
            info = ImageInfo.model_validate(
                {
                    "format": image.format,
                    "widthPx": pixels.width,
                    "heightPx": pixels.height,
                    "orientation": orientation,
                }
            )
            pixels.thumbnail((256, 256))
            pixels.save(folder / "thumb", format="PNG")
            sys.stdout.write(info.model_dump_json())
            return 0
    except Image.DecompressionBombError:
        return 2
    except (UnidentifiedImageError, ValueError, SyntaxError, OSError) as exc:
        if isinstance(exc, OSError) and exc.errno == 28:
            return 3
        return 1


if __name__ == "__main__":
    sys.exit(decode(DecodeImage.model_validate_json(sys.stdin.buffer.read()).folder))
