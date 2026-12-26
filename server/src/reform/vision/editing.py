"""Chỉnh ảnh trên hệ tọa độ tâm pixel sau khi xử lý EXIF."""

from dataclasses import dataclass

import cv2
import numpy as np
from numpy.typing import NDArray

from reform.contracts.assets import MAX_PIXELS
from reform.contracts.errors import ReformError
from reform.contracts.spec import Plane, View
from reform.vision.mask import mask_by_contrast

Pixels = NDArray[np.uint8]
Matrix = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class Edited:
    rgba: Pixels
    mask: NDArray[np.bool_]
    image_from_oriented: Matrix
    source_size_px: tuple[int, int]


def _rectify(rgba: Pixels, plane: Plane) -> tuple[Pixels, Matrix]:
    h, w = rgba.shape[:2]
    pts = np.array(plane.points, np.float32)
    if (pts < 0).any() or (pts > [w - 1, h - 1]).any() or not cv2.isContourConvex(pts):
        raise ReformError("PLANE_INVALID")
    edges = np.roll(pts, -1, axis=0) - pts
    lengths = np.linalg.norm(edges, axis=1)
    sin_angles = np.linalg.det(np.stack([edges, np.roll(edges, -1, axis=0)], axis=1)) / (
        lengths * np.roll(lengths, -1)
    )
    if lengths.min() < 4 or sin_angles.min() < 0.025:
        raise ReformError("PLANE_INVALID")
    span = max(4, round(max(lengths[0], lengths[2])))
    rise = round(span / plane.aspect)
    if rise < 4 or (rise + 1) * (span + 1) > MAX_PIXELS or max(rise, span) >= 32766:
        raise ReformError("PLANE_INVALID")
    target = np.array([[0, 0], [span, 0], [span, rise], [0, rise]], np.float32)
    transform = np.asarray(cv2.getPerspectiveTransform(pts, target), np.float64)
    return np.asarray(cv2.warpPerspective(rgba, transform, (span + 1, rise + 1))), transform


def _base(rgba: Pixels, view: View) -> Pixels:
    alpha = rgba[:, :, 3]
    if view.segmentation == "alpha" or (view.segmentation in (None, "auto") and alpha.min() < 255):
        return (alpha >= 128).astype(np.uint8)
    if view.segmentation == "threshold":
        gray = cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
        return (gray <= (view.threshold if view.threshold is not None else 128)).astype(np.uint8)
    return mask_by_contrast(rgba[:, :, :3]).astype(np.uint8)


def apply_edits(rgba: Pixels, mask: Pixels, view: View) -> Pixels:
    h, w = mask.shape
    result = mask.copy()
    for edit in view.edits:
        if edit.action == "invert":
            result = 1 - result
            continue
        points = np.asarray(edit.points)
        if (points < 0).any() or (points > [w - 1, h - 1]).any():
            raise ReformError("VALIDATION_FAILED", "edits")
        path = np.rint(points).astype(np.int32)
        value = int(edit.action in ("keep", "polygon", "fill"))
        if edit.action in ("polygon", "cut"):
            cv2.fillPoly(result, [path], value)
        elif edit.action in ("fill", "remove"):
            cv2.floodFill(result, None, tuple(path[0]), value)
        elif edit.action == "grab":
            x, y = path.min(axis=0)
            width, height = path.max(axis=0) - path.min(axis=0)
            if width < 3 or height < 3 or w * h > 4_000_000:
                raise ReformError("VALIDATION_FAILED", "grab")
            cv2.setRNGSeed(0)
            labels = np.zeros_like(result)
            cv2.grabCut(
                cv2.cvtColor(rgba, cv2.COLOR_RGBA2RGB),
                labels,
                (int(x), int(y), int(width), int(height)),
                np.zeros((1, 65), dtype=np.float64),
                np.zeros((1, 65), dtype=np.float64),
                3,
                cv2.GC_INIT_WITH_RECT,
            )
            result = labels % 2
        else:
            radius = edit.radius_px or 8
            if len(path) == 1:
                cv2.circle(result, tuple(path[0]), radius, value, -1)
            else:
                cv2.polylines(result, [path], False, value, 2 * radius)
    return result


def edit_image(original: Pixels, view: View) -> Edited:
    h, w = original.shape[:2]
    turns = (view.rotation_deg or 0) // 90
    matrix = np.eye(3)
    for _ in range(turns):
        matrix = np.array([[0, -1, h - 1], [1, 0, 0], [0, 0, 1]]) @ matrix
        w, h = h, w
    x, y, cw, ch = view.crop or (0, 0, w, h)
    if min(x, y) < 0 or min(cw, ch) < 2 or x + cw > w or y + ch > h:
        raise ReformError("VALIDATION_FAILED", "crop")
    matrix[:2, 2] -= (x, y)
    pixels = np.ascontiguousarray(np.rot90(original, -turns)[y : y + ch, x : x + cw])
    try:
        if view.plane:
            pixels, warp = _rectify(pixels, view.plane)
            matrix = warp @ matrix
        mask = apply_edits(pixels, _base(pixels, view), view)
    except cv2.error:
        raise ReformError("VALIDATION_FAILED", "edits") from None
    return Edited(pixels, mask.astype(bool), matrix, (w, h))


def quality(rgba: Pixels) -> tuple[float, float]:
    gray = cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var()), float((gray >= 250).mean() * 100)


def overlay(mask: NDArray[np.bool_]) -> Pixels:
    raw = mask.astype(np.uint8)
    edge = cv2.morphologyEx(raw, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    layer = np.zeros((*mask.shape, 4), np.uint8)
    layer[~mask] = (31, 52, 60, 130)
    layer[mask] = (0, 175, 150, 52)
    layer[edge > 0] = (74, 255, 213, 255)
    return layer
