"""Kiểm GLB bằng công cụ chính thức của Khronos, chạy ở tiến trình Node riêng."""

import json
import subprocess
from pathlib import Path

from reform.exchange.glb import encode_glb
from washer_model import build_washer

REPO = Path(__file__).parents[3]


# Ảnh có cạnh không phải lũy thừa của 2 vẫn hợp lệ trong glTF 2.0; Validator chỉ ghi chú.
ACCEPTED_NOTES = {"IMAGE_NPOT_DIMENSIONS"}


def test_washer_glb_has_no_validator_errors_or_warnings(tmp_path: Path) -> None:
    path = tmp_path / "vòng đệm.glb"
    path.write_bytes(encode_glb(*build_washer(), name="washer"))
    result = subprocess.run(
        ["node", "tools/validate-gltf.mjs", str(path)],
        cwd=REPO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert result.stdout, result.stderr
    report = json.loads(result.stdout)
    assert {message["code"] for message in report["issues"]["messages"]} <= ACCEPTED_NOTES
    assert report["info"]["totalTriangleCount"] > 0
    assert report["info"]["resources"][0]["storage"] == "glb"
