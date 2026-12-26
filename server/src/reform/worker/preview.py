import base64
import math
import sys
from dataclasses import replace
from io import BytesIO

from PIL import Image
from pydantic import TypeAdapter

from reform.contracts.editing import EditInput
from reform.contracts.errors import ReformError
from reform.contracts.preview import PreviewInput, PreviewOutput
from reform.render.camera import fit_camera
from reform.render.raster import render
from reform.worker.build import model
from reform.worker.editing import inspect_mask


def main() -> None:
    parser = TypeAdapter(PreviewInput | EditInput)
    cached = None
    previous = None
    for line in sys.stdin.buffer:
        request = parser.validate_json(line)
        if isinstance(request, EditInput):
            try:
                output = PreviewOutput(mask=inspect_mask(request))
            except ReformError as exc:
                output = PreviewOutput(error=exc.code)
            sys.stdout.buffer.write(output.model_dump_json().encode("utf-8") + b"\n")
            sys.stdout.flush()
            continue
        camera = request.camera
        try:
            if cached is None or previous != request.build:
                cached = model(request.build, preview=True)
                previous = request.build
            mesh, materials = cached
            yaw = math.radians(camera.yaw_deg)
            pitch = math.radians(camera.pitch_deg)
            eye = (
                math.sin(yaw) * math.cos(pitch),
                math.sin(pitch),
                math.cos(yaw) * math.cos(pitch),
            )
            up = (
                -math.sin(yaw) * math.sin(pitch),
                math.cos(pitch),
                -math.cos(yaw) * math.sin(pitch),
            )
            view = fit_camera(mesh.positions_mm, eye, up, camera.size_px)
            frame = render(mesh, materials, replace(view, px_per_mm=view.px_per_mm * camera.zoom))
            if camera.wireframe:
                ids = frame.triangle_ids
                frame.rgb[1:][ids[1:] != ids[:-1]] = (10, 58, 60)
                frame.rgb[:, 1:][ids[:, 1:] != ids[:, :-1]] = (10, 58, 60)
            buf = BytesIO()
            Image.fromarray(frame.rgb).save(buf, format="PNG")
            result = PreviewOutput(png=base64.b64encode(buf.getvalue()).decode("ascii"))
        except ReformError as exc:
            result = PreviewOutput(error=exc.code)
        sys.stdout.write(result.model_dump_json() + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
