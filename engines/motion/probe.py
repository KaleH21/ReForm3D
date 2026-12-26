"""Phép thử gói chuyển động: giải mã video tốc độ khung thay đổi và tìm mốc cơ thể trên CPU.

Clip là hình người vẽ tổng hợp đang giơ một tay, nên không dùng ảnh người thật. Mô hình của
MediaPipe được chạy bằng OpenCV vì thư viện MediaPipe gửi nhật ký về Google và không tắt được.
In một dòng JSON. Mã thoát 0 khi thời gian khung, bên trái/phải và vị trí cổ tay đều khớp.
"""

import json
import sys
import tempfile
import time
import zipfile
from fractions import Fraction
from pathlib import Path

import av
import cv2
import numpy as np

WIDTH, HEIGHT = 480, 640
PERSON_BOX = (-80, 20, 640)  # x, y, cạnh hình vuông: vùng người dùng khoanh
MODEL_INPUT_PX = 256
MODEL = Path(__file__).parent / "vendor" / "pose_landmarker_lite.task"
# Bước thời gian không đều để lộ mã giả định tốc độ khung cố định.
TIMES_MS = np.cumsum([0, *([40, 40, 80, 33, 60] * 4)])
SHOULDER, UPPER_ARM, FOREARM = np.array([290.0, 215.0]), 75.0, 70.0
# Người đối diện máy quay: tay trái của nhân vật nằm bên phải ảnh.
LEFT_WRIST, RIGHT_WRIST, NOSE = 15, 16, 0

SKIN, SHIRT, TROUSERS, HAIR = (150, 180, 225), (150, 70, 40), (70, 60, 55), (30, 40, 60)


def left_wrist_at(progress: float) -> tuple[np.ndarray, np.ndarray]:
    """Khuỷu và cổ tay khi tay giơ từ xuôi xuống tới thẳng lên."""
    angle = np.radians(75 - 150 * progress)  # dương là hướng xuống
    direction = np.array([np.cos(angle), np.sin(angle)])
    elbow = SHOULDER + UPPER_ARM * direction
    return elbow, elbow + FOREARM * direction


def _limb(image: np.ndarray, start, end, width: int, color) -> None:
    """Đoạn tròn đầu, tối dần ra mép cho có khối."""
    a, b = (tuple(round(v) for v in point) for point in (start, end))
    for step in range(5):
        shade = 0.65 + 0.35 * step / 4
        cv2.line(
            image,
            a,
            b,
            tuple(int(c * shade) for c in color),
            int(width * (1 - step * 0.17)),
            cv2.LINE_AA,
        )


def draw_person(progress: float) -> np.ndarray:
    image = np.full((HEIGHT, WIDTH, 3), (215, 220, 222), np.uint8)
    image[560:] = (170, 178, 185)
    for x in (212, 268):
        _limb(image, (x, 380), (x, 480), 42, TROUSERS)
        _limb(image, (x, 480), (x, 580), 34, TROUSERS)
        _limb(image, (x, 588), (x + (6 if x > 240 else -6), 598), 26, (40, 40, 45))
    _limb(image, (240, 160), (240, 200), 30, SKIN)
    torso = np.array([[186, 200], [294, 200], [284, 300], [288, 385], [192, 385], [196, 300]])
    cv2.fillPoly(image, [torso], SHIRT, cv2.LINE_AA)
    _limb(image, (190, 215), (175, 290), 32, SHIRT)
    _limb(image, (175, 290), (168, 360), 24, SKIN)
    cv2.circle(image, (167, 368), 14, SKIN, -1, cv2.LINE_AA)
    elbow, wrist = left_wrist_at(progress)
    _limb(image, SHOULDER, elbow, 32, SHIRT)
    _limb(image, elbow, wrist, 24, SKIN)
    cv2.circle(image, tuple(int(v) for v in wrist + (wrist - elbow) * 0.12), 14, SKIN, -1)

    cv2.ellipse(image, (240, 118), (42, 52), 0, 0, 360, HAIR, -1, cv2.LINE_AA)
    cv2.ellipse(image, (240, 126), (36, 46), 0, 0, 360, SKIN, -1, cv2.LINE_AA)
    for x in (226, 254):
        cv2.ellipse(image, (x, 118), (7, 4), 0, 0, 360, (250, 250, 250), -1, cv2.LINE_AA)
        cv2.circle(image, (x, 118), 3, (40, 30, 30), -1, cv2.LINE_AA)
        cv2.line(image, (x - 8, 108), (x + 8, 108), HAIR, 3, cv2.LINE_AA)
    cv2.line(image, (240, 120), (237, 136), (110, 140, 190), 3, cv2.LINE_AA)
    cv2.ellipse(image, (240, 150), (12, 4), 0, 0, 180, (90, 90, 170), 3, cv2.LINE_AA)
    return cv2.GaussianBlur(image, (0, 0), 1.0)


def write_clip(path: Path) -> None:
    with av.open(str(path), "w") as container:
        stream = container.add_stream("mpeg4", rate=30)
        stream.cctx.width, stream.cctx.height, stream.cctx.pix_fmt = WIDTH, HEIGHT, "yuv420p"
        stream.codec_context.bit_rate = 4_000_000
        stream.codec_context.time_base = Fraction(1, 1000)
        for index, time_ms in enumerate(TIMES_MS):
            frame = av.VideoFrame.from_ndarray(
                draw_person(index / (len(TIMES_MS) - 1)), format="bgr24"
            )
            frame.pts, frame.time_base = int(time_ms), Fraction(1, 1000)
            container.mux(stream.encode(frame))
        container.mux(stream.encode())


def read_clip(path: Path) -> list[tuple[float, np.ndarray]]:
    with av.open(str(path)) as container:
        return [
            (float(frame.pts * frame.time_base) * 1000, frame.to_ndarray(format="rgb24"))
            for frame in container.decode(video=0)
        ]


def find_landmarks(frames: list[tuple[float, np.ndarray]]) -> list[np.ndarray | None]:
    """Mốc (33, 2) theo pixel ảnh, hoặc None khi mô hình không chắc có người."""
    cv2.setNumThreads(2)
    with zipfile.ZipFile(MODEL) as bundle:
        content = np.frombuffer(bundle.read("pose_landmarks_detector.tflite"), np.uint8)
    network = cv2.dnn.readNetFromTFLite(content)
    left, top, side = PERSON_BOX
    scale = MODEL_INPUT_PX / side
    crop_from_image = np.array([[scale, 0, -left * scale], [0, scale, -top * scale]])

    found: list[np.ndarray | None] = []
    for _, pixels in frames:
        crop = cv2.warpAffine(
            pixels, crop_from_image, (MODEL_INPUT_PX, MODEL_INPUT_PX), flags=cv2.INTER_AREA
        )
        network.setInput(crop.astype(np.float32).transpose(2, 0, 1)[None] / 255)
        landmarks, presence = network.forward(["Identity", "Identity_1"])
        # 39 mốc x 5 giá trị (x, y, z, thấy rõ, có mặt); 33 mốc đầu là cơ thể.
        points = landmarks.reshape(39, 5)[:33, :2] / scale + (left, top)
        found.append(points if presence.item() > 0.5 else None)
    return found


def main() -> int:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "vẫy tay.mp4"
        write_clip(path)
        frames = read_clip(path)
    timing_error_ms = (
        float(np.abs(np.array([t for t, _ in frames]) - TIMES_MS).max())
        if len(frames) == len(TIMES_MS)
        else None
    )
    started = time.perf_counter()
    poses = find_landmarks(frames)
    seconds = time.perf_counter() - started
    errors, sides_ok = [], True
    for index, pose in enumerate(poses):
        if pose is None:
            continue
        _, wrist = left_wrist_at(index / (len(TIMES_MS) - 1))
        errors.append(float(np.linalg.norm(pose[LEFT_WRIST] - wrist)))
        sides_ok &= bool(pose[LEFT_WRIST, 0] > pose[RIGHT_WRIST, 0])
    detected = len(errors)
    median_error = float(np.median(errors)) if errors else None
    report = {
        "frames": len(frames),
        "timingErrorMs": timing_error_ms,
        "framesWithPose": detected,
        "sidesCorrect": sides_ok and detected > 0,
        "wristMedianErrorPx": median_error,
        "wristMaxErrorPx": max(errors, default=None),
        "msPerFrame": round(1000 * seconds / len(frames)),
    }
    print(json.dumps(report))
    ok = (
        timing_error_ms is not None
        and timing_error_ms <= 1
        and detected >= 0.9 * len(frames)
        and report["sidesCorrect"]
        and median_error is not None
        and median_error <= 0.05 * HEIGHT
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
