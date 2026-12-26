import { expect, test } from 'vitest';
import { readLength } from '../../shared/lib/length';
import { canvasTransform, exifMatrix, inverse, mapPoint } from './coordinates';

test('UX-01 round trips all EXIF orientations, crop, perspective, zoom, pan and DPI', () => {
  for (let exif = 1; exif <= 8; exif++) {
    for (const dpi of [1, 1.25, 2, 3]) {
      const oriented = exifMatrix(exif, 800, 500);
      const rectify = [1.1, 0.03, -20, -0.01, 1.2, -7, 0.0008, 0.0001, 1];
      const screen = canvasTransform(400, 360, 830, 552, 2.35, 67, -33, dpi);
      const start: [number, number] = [247.234, 128.913];
      const canvas = mapPoint(screen, mapPoint(rectify, mapPoint(oriented, start)));
      const recovered = mapPoint(
        inverse(oriented),
        mapPoint(inverse(rectify), mapPoint(inverse(screen), canvas)),
      );
      expect(Math.hypot(recovered[0] - start[0], recovered[1] - start[1])).toBeLessThan(1e-8);
    }
  }
  expect(mapPoint(exifMatrix(6, 800, 500), [0, 0])).toEqual([499, 0]);
});
test('length accepts a positive decimal, rejects ambiguous input', () => {
  expect(readLength('1,25', 'cm')).toBe(12.5);
  expect(readLength('1.25', 'in')).toBe(31.75);
  for (const bad of ['', '0', '-1', '1,2.3', '1e2', 'NaN'])
    expect(readLength(bad, 'mm')).toBeNull();
});
