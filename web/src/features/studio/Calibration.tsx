import { useState } from 'react';
import type { Spec, View } from '../../shared/api/projects';
import { displayLength, readLength, type Unit } from '../../shared/lib/length';
import type { Point } from './coordinates';
import type { Mask } from './Stage';

export function Coordinates({ mask, add }: { mask: Mask; add: (p: Point) => void }) {
  const [x, setX] = useState('');
  const [y, setY] = useState('');
  const good = (value: string, size: number) =>
    /^\d+([.,]\d+)?$/.test(value) && Number(value.replace(',', '.')) < size;
  return (
    <form
      className="coordinates"
      onSubmit={(e) => {
        e.preventDefault();
        add([Number(x.replace(',', '.')), Number(y.replace(',', '.'))]);
        setX('');
        setY('');
      }}
    >
      <label>
        X (px)
        <input inputMode="decimal" value={x} onChange={(e) => setX(e.target.value)} />
      </label>
      <label>
        Y (px)
        <input inputMode="decimal" value={y} onChange={(e) => setY(e.target.value)} />
      </label>
      <button type="submit" disabled={!good(x, mask.widthPx) || !good(y, mask.heightPx)}>
        Đặt điểm
      </button>
    </form>
  );
}

export function Calibration({
  points,
  spec,
  change,
}: {
  points: Point[];
  spec: Spec;
  change: (s: Spec) => void;
}) {
  const [unit, select] = useState<Unit>('mm');
  const [raw, write] = useState('');
  const [exact, keep] = useState<number | null>(null);
  const [a, b] = points;
  const distance = a && b ? Math.hypot(a[0] - b[0], a[1] - b[1]) : 0;
  const mm = exact ?? readLength(raw, unit);
  const ratio = spec.scale.mmPerPx;
  return (
    <>
      <p>Chọn hai điểm cách nhau ít nhất 5 px trên cùng mặt phẳng.</p>
      {a && b && (
        <p className="measure">
          {distance.toFixed(2)} px {ratio && ` · ${displayLength(distance * ratio, unit)} ${unit}`}
        </p>
      )}
      <div className="pair">
        <label>
          Chiều dài chuẩn
          <input
            inputMode="decimal"
            value={raw}
            onChange={(e) => {
              write(e.target.value);
              keep(null);
            }}
          />
        </label>
        <label>
          Đơn vị
          <select
            value={unit}
            onChange={(e) => {
              const u = e.target.value;
              if (u === 'in' || u === 'mm' || u === 'cm') {
                if (mm) {
                  write(displayLength(mm, u));
                  keep(mm);
                }
                select(u);
              }
            }}
          >
            <option>mm</option>
            <option>cm</option>
            <option>in</option>
          </select>
        </label>
      </div>
      {raw && !mm && <p role="alert">Nhập một số dương, ví dụ 40 hoặc 12,5.</p>}
      <button
        type="button"
        className="primary"
        disabled={!mm || distance < 5}
        onClick={() => {
          if (!mm || !a || !b) return;
          change({
            ...spec,
            scale: { mode: 'metric', mmPerPx: mm / distance, segment: [a, b], lengthMm: mm },
            measurements: [
              ...(spec.measurements ?? []).filter((m) => m.target !== 'scale'),
              {
                id: crypto.randomUUID(),
                target: 'scale',
                role: 'fit',
                source: 'measured',
                valueMm: mm,
              },
            ],
          });
        }}
      >
        Đặt tỷ lệ
      </button>
      {ratio && <p>Chọn hai điểm khác để đo thử. Chỉ nhấn Đặt tỷ lệ khi muốn thay chuẩn.</p>}
    </>
  );
}

export function Crop({ view, mask, apply }: { view: View; mask: Mask; apply: (v: View) => void }) {
  const [box, update] = useState<NonNullable<View['crop']>>(
    view.crop ?? [0, 0, mask.sourceWidthPx, mask.sourceHeightPx],
  );
  const [x, y, w, h] = box;
  const valid =
    box.every(Number.isInteger) &&
    x >= 0 &&
    y >= 0 &&
    w >= 2 &&
    h >= 2 &&
    x + w <= mask.sourceWidthPx &&
    y + h <= mask.sourceHeightPx;
  return (
    <details>
      <summary>Cắt ảnh</summary>
      <p>
        Khung sau xoay {mask.sourceWidthPx} × {mask.sourceHeightPx} px. Cắt lại sẽ đặt lại nét sửa,
        mặt phẳng và tỷ lệ.
      </p>
      <div className="pair">
        {['Trái', 'Trên', 'Rộng', 'Cao'].map((name, i) => (
          <label key={name}>
            {name} (px)
            <input
              type="number"
              min="0"
              value={box[i]}
              onChange={(e) => {
                const next: typeof box = [...box];
                next[i] = Number(e.target.value);
                update(next);
              }}
            />
          </label>
        ))}
      </div>
      <button
        type="button"
        disabled={!valid}
        onClick={() => apply({ ...view, crop: box, plane: null, edits: [], landmarks: [] })}
      >
        Cắt theo khung
      </button>
      <button
        type="button"
        onClick={() => apply({ ...view, crop: null, plane: null, edits: [], landmarks: [] })}
      >
        Khôi phục khung
      </button>
    </details>
  );
}

export function Rectify({
  points,
  view,
  apply,
}: {
  points: Point[];
  view: View;
  apply: (v: View) => void;
}) {
  const [ratio, set] = useState('1');
  const value = readLength(ratio, 'mm');
  const [a, b, c, d] = points;
  return (
    <>
      <p>
        Chọn bốn góc theo chiều kim đồng hồ từ góc trên trái. Chỉ đo trên mặt phẳng này. Nắn lại sẽ
        đặt lại nét sửa và tỷ lệ.
      </p>
      <label>
        Tỷ lệ rộng / cao
        <input inputMode="decimal" value={ratio} onChange={(e) => set(e.target.value)} />
      </label>
      <button
        type="button"
        disabled={!d || !value || !!view.plane}
        onClick={() => {
          if (a && b && c && d && value)
            apply({
              ...view,
              plane: { points: [a, b, c, d], aspect: value },
              edits: [],
              landmarks: [],
            });
        }}
      >
        Nắn phối cảnh
      </button>
      {view.plane && (
        <button
          type="button"
          onClick={() => apply({ ...view, plane: null, edits: [], landmarks: [] })}
        >
          Bỏ nắn
        </button>
      )}
    </>
  );
}
