import type { components } from '../../shared/api/schema';
export type Point = NonNullable<components['schemas']['MaskEdit']['points']>[number];

export function mapPoint(matrix: number[], [x, y]: Point): Point {
  const [a = 0, b = 0, c = 0, d = 0, e = 0, f = 0, g = 0, h = 0, i = 0] = matrix;
  const z = g * x + h * y + i;
  if (!Number.isFinite(z) || Math.abs(z) < 1e-12) throw new Error('Điểm nằm ngoài mặt phẳng');
  return [(a * x + b * y + c) / z, (d * x + e * y + f) / z];
}
export function inverse(matrix: number[]) {
  const [a = 0, b = 0, c = 0, d = 0, e = 0, f = 0, g = 0, h = 0, i = 0] = matrix;
  const det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g);
  if (Math.abs(det) < 1e-12) throw new Error('Ma trận suy biến');
  return [
    e * i - f * h,
    c * h - b * i,
    b * f - c * e,
    f * g - d * i,
    a * i - c * g,
    c * d - a * f,
    d * h - e * g,
    b * g - a * h,
    a * e - b * d,
  ].map((value) => value / det);
}
export function canvasTransform(
  w: number,
  h: number,
  width: number,
  height: number,
  zoom: number,
  dx: number,
  dy: number,
  dpi: number,
) {
  const ratio = 0.86 * Math.min(width / w, height / h) * zoom;
  return [
    ratio * dpi,
    0,
    (width / 2 + dx - ((w - 1) * ratio) / 2) * dpi,
    0,
    ratio * dpi,
    (height / 2 + dy - ((h - 1) * ratio) / 2) * dpi,
    0,
    0,
    1,
  ];
}
export function exifMatrix(exif: number, width: number, height: number) {
  const w = width - 1,
    h = height - 1;
  const matrix = [
    [1, 0, 0, 0, 1, 0],
    [-1, 0, w, 0, 1, 0],
    [-1, 0, w, 0, -1, h],
    [1, 0, 0, 0, -1, h],
    [0, 1, 0, 1, 0, 0],
    [0, -1, h, 1, 0, 0],
    [0, -1, h, -1, 0, w],
    [0, 1, 0, -1, 0, w],
  ][exif - 1];
  if (!matrix) throw new Error('Hướng EXIF không hợp lệ');
  return [...matrix, 0, 0, 1];
}
