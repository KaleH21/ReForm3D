import { useEffect, useRef, useState } from 'react';
import { explain, response } from '../../shared/api/projects';
import type { components } from '../../shared/api/schema';

const angles = [
  ['Mặt trước', 0, 0],
  ['Mặt sau', 180, 0],
  ['Cạnh', 90, 0],
  ['Phối cảnh', 35, 25],
] as const;
type Props = { id: string; version: number; dirty: boolean; ready: boolean; relative: boolean };
export function Model({ id, version, dirty, ready, relative }: Props) {
  const [clientId] = useState(() => crypto.randomUUID());
  const seq = useRef(0);
  const [angle, setAngle] = useState<[number, number]>([35, 25]);
  const [yawDeg, pitchDeg] = angle;
  const [zoom, magnify] = useState(1);
  const [wireframe, wire] = useState(false);
  const [retry, again] = useState(0);
  const [picture, show] = useState<{ src: string; key: string; angle: string }>();
  const [error, fail] = useState('');
  const drag = useRef<{ x: number; y: number } | null>(null);
  const key = JSON.stringify([id, version, yawDeg, pitchDeg, zoom, wireframe, retry]);
  const current = picture?.key === key && !dirty;
  const src = picture?.src;
  useEffect(
    () => () => {
      if (src) URL.revokeObjectURL(src);
    },
    [src],
  );
  useEffect(() => {
    fail('');
    if (dirty || !ready) return;
    let active = true;
    const timer = setTimeout(async () => {
      try {
        const camera: components['schemas']['CameraRequest'] = {
          clientId,
          sequence: ++seq.current,
          draftVersion: version,
          yawDeg,
          pitchDeg,
          zoom,
          wireframe,
          sizePx: 512,
        };
        const blob = await (await response(`/projects/${id}/preview`, 'POST', camera)).blob();
        if (active)
          show({ src: URL.createObjectURL(blob), key, angle: [yawDeg, pitchDeg].join(',') });
      } catch (e) {
        if (active) fail(explain(e));
      }
    }, 90);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [id, clientId, version, key, yawDeg, pitchDeg, dirty, ready, zoom, wireframe]);
  function rotate(x: number, y: number) {
    setAngle(([a, b]) => [(a + x) % 360, Math.max(-90, Math.min(90, b + y))]);
  }
  if (!ready) return <p className="wait">Nhập độ dày ở mục Khối đùn để xem thử.</p>;
  return (
    <div className="stage">
      <div className="row stageTools">
        {angles.map(([name, a, b]) => (
          <button
            key={name}
            type="button"
            aria-pressed={a === yawDeg && b === pitchDeg}
            onClick={() => setAngle([a, b])}
          >
            {name}
          </button>
        ))}
        <button type="button" aria-pressed={wireframe} onClick={() => wire(!wireframe)}>
          Lưới
        </button>
        {current && picture && (
          <a download="reform.png" href={picture.src}>
            Chụp PNG
          </a>
        )}
      </div>
      <div className="orbit">
        <button
          type="button"
          aria-label="Xoay bằng các phím mũi tên"
          className="orbitPad"
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            drag.current = { x: e.clientX, y: e.clientY };
          }}
          onLostPointerCapture={() => {
            drag.current = null;
          }}
          onPointerMove={(e) => {
            if (!drag.current) return;
            rotate(drag.current.x - e.clientX, e.clientY - drag.current.y);
            drag.current = { x: e.clientX, y: e.clientY };
          }}
          onKeyDown={(e) => {
            if (!e.key.startsWith('Arrow')) return;
            e.preventDefault();
            rotate(
              e.key === 'ArrowLeft' ? -15 : e.key === 'ArrowRight' ? 15 : 0,
              e.key === 'ArrowDown' ? -15 : e.key === 'ArrowUp' ? 15 : 0,
            );
          }}
        >
          {picture && (
            <img draggable={false} src={picture.src} data-angle={picture.angle} alt="Xem thử CPU" />
          )}
        </button>
        {error ? (
          <div className="wait" role="alert">
            {error}{' '}
            <button type="button" onClick={() => again(retry + 1)}>
              Thử lại
            </button>
          </div>
        ) : (
          !current && <span className="wait">Đang cập nhật góc nhìn…</span>
        )}
      </div>
      <div className="row stageTools">
        <span>
          {yawDeg.toFixed(0)}° / {pitchDeg.toFixed(0)}°
        </span>
        <input
          type="range"
          aria-label="Zoom mô hình"
          min="25"
          max="400"
          step="5"
          value={Math.round(zoom * 100)}
          onChange={(e) => magnify(+e.target.value / 100)}
        />
        <button type="button" onClick={() => magnify(1)}>
          Vừa khung
        </button>
        <small>
          {relative ? 'Tương đối · 1 px = 1 đơn vị' : 'Kéo để xoay · Phím mũi tên ±15°'}
        </small>
      </div>
    </div>
  );
}
