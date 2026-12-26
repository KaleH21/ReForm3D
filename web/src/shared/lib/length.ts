const units = { mm: 1, cm: 10, in: 25.4 };
export type Unit = keyof typeof units;
export function readLength(raw: string, unit: Unit) {
  const value = raw.trim();
  if (!/^\d+(?:[.,]\d+)?$/.test(value)) return null;
  const mm = Number(value.replace(',', '.')) * units[unit];
  return Number.isFinite(mm) && mm > 0 ? mm : null;
}
export function displayLength(mm: number, unit: Unit) {
  return (mm / units[unit]).toLocaleString('vi-VN', {
    maximumFractionDigits: 6,
    useGrouping: false,
  });
}
