import { type PointerEvent, useEffect, useRef, useState } from 'react';
import type { components } from '../../shared/api/schema';
import { canvasTransform, inverse, mapPoint, type Point } from './coordinates';
export type Mask = components['schemas']['MaskResult'];
export type Edit = components['schemas']['MaskEdit'];
export type Tool = Exclude<Edit['action'], 'invert'> | 'measure' | 'pan' | 'rectify';
export const toolNames: Tool[] = [
  'measure',
  'pan',
  'keep',
  'erase',
  'fill',
  'remove',
  'polygon',
  'cut',
  'grab',
  'rectify',
];
export const tools: Record<Tool, string> = {
  keep: 'Cọ giữ',
  erase: 'Cọ xóa',
  fill: 'Lấp vùng',
  remove: 'Bỏ vùng',
  polygon: 'Đa giác giữ',
  cut: 'Đa giác xóa',
  grab: 'GrabCut',
  measure: 'Đo',
  rectify: 'Nắn ảnh',
  pan: 'Di chuyển',
};

type Props = {
  mask: Mask;
  tool: Tool;
  points: Point[];
  radius: number;
  showMask: boolean;
  add: (point: Point) => void;
  apply: (points: Point[]) => void;
  reset: () => void;
};
export function Stage({ mask, tool, points, radius, showMask, add, apply, reset }: Props) {
  const ref = useRef<SVGSVGElement>(null);
  const [size, resize] = useState({ w: 800, h: 600 });
  const [zoom, setZoom] = useState(1);
  const [pan, move] = useState<Point>([0, 0]);
  const [light, toggle] = useState(true);
  const drag = useRef<Point | undefined>(undefined);
  const space = useRef(false);
  const path = useRef<Point[]>([]);
  const [stroke, draw] = useState<Point[]>([]);
  const [cursor, hover] = useState<Point>();
  const w = mask.widthPx,
    h = mask.heightPx;
  const dpi = window.devicePixelRatio || 1;
  const transform = canvasTransform(w, h, size.w, size.h, zoom, pan[0], pan[1], dpi);
  const [ratio = 1, , left = 0, , , top = 0] = transform;
  const scale = ratio / dpi;
  const brush = tool === 'keep' || tool === 'erase';
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const observer = new ResizeObserver(([entry]) => {
      if (entry) resize({ w: entry.contentRect.width, h: entry.contentRect.height });
    });
    observer.observe(el);
    return () => observer.disconnect();
  }, []);
  function fit() {
    move([0, 0]);
    setZoom(1);
  }
  function pixel(e: PointerEvent<SVGSVGElement>): Point {
    const bounds = e.currentTarget.getBoundingClientRect();
    const [x, y] = mapPoint(inverse(transform), [
      (e.clientX - bounds.x) * dpi,
      (e.clientY - bounds.y) * dpi,
    ]);
    return [Math.min(w - 1, Math.max(0, x)), Math.min(h - 1, Math.max(0, y))];
  }
  function cancel() {
    drag.current = undefined;
    path.current = [];
    draw([]);
  }
  function down(e: PointerEvent<SVGSVGElement>) {
    if (!e.isPrimary) return;
    e.currentTarget.focus();
    const p = pixel(e);
    if (space.current || tool === 'pan' || e.button === 1)
      drag.current = [e.clientX - pan[0], e.clientY - pan[1]];
    else if (brush) {
      path.current = [p];
      draw([p]);
    } else {
      add(p);
      return;
    }
    e.currentTarget.setPointerCapture(e.pointerId);
  }
  function motion(e: PointerEvent<SVGSVGElement>) {
    if (!e.isPrimary) return;
    const p = pixel(e);
    hover(p);
    if (drag.current) move([e.clientX - drag.current[0], e.clientY - drag.current[1]]);
    if (path.current.length && path.current.length < 4096) {
      path.current.push(p);
      draw([...path.current]);
    }
  }
  function magnify(factor: number) {
    setZoom((current) => Math.min(10, Math.max(0.25, current * factor)));
  }
  return (
    <div className="stage">
      <div className="stageTools row">
        <strong>{tools[tool]}</strong>
        <button type="button" onClick={() => toggle(!light)}>
          Đổi nền
        </button>
        <button type="button" title="Thu nhỏ" onClick={() => magnify(0.8)}>
          −
        </button>
        <output>{Math.round(zoom * 100)}%</output>
        <button type="button" title="Phóng to" onClick={() => magnify(1.25)}>
          +
        </button>
        <button type="button" onClick={fit}>
          Vừa khung
        </button>
      </div>
      <div className={`canvasWrap ${light ? '' : 'dark'}`}>
        <svg
          ref={ref}
          role="application"
          aria-label="Vùng chỉnh ảnh"
          // biome-ignore lint/a11y/noNoninteractiveTabindex: Vùng vẽ tương tác nhận phím F, Escape và các phím mũi tên.
          tabIndex={0}
          className={tool === 'pan' ? 'grab' : ''}
          onKeyDown={(e) => {
            if (e.key === ' ') {
              e.preventDefault();
              space.current = true;
            }
            if (e.key === 'Escape') {
              cancel();
              reset();
            }
            if (e.key.toLowerCase() === 'f') fit();
            if (e.key.startsWith('Arrow')) {
              e.preventDefault();
              move(([x, y]) => [
                x + (e.key === 'ArrowLeft' ? -12 : e.key === 'ArrowRight' ? 12 : 0),
                y + (e.key === 'ArrowUp' ? -12 : e.key === 'ArrowDown' ? 12 : 0),
              ]);
            }
          }}
          onKeyUp={(e) => {
            if (e.key === ' ') space.current = false;
          }}
          onBlur={() => {
            space.current = false;
            cancel();
          }}
          onPointerLeave={() => hover(undefined)}
          onPointerCancel={cancel}
          onPointerDown={down}
          onPointerMove={motion}
          onPointerUp={(e) => {
            if (!e.isPrimary) return;
            if (path.current.length) apply(path.current);
            cancel();
          }}
        >
          <title>Ảnh đã xoay. Giữ Space và kéo để di chuyển, F để vừa khung.</title>
          <g transform={`translate(${left / dpi} ${top / dpi}) scale(${scale})`}>
            <image
              href={`data:image/png;base64,${mask.photoPng}`}
              x={-0.5}
              y={-0.5}
              width={w}
              height={h}
              preserveAspectRatio="none"
            />
            {showMask && (
              <image
                href={`data:image/png;base64,${mask.maskPng}`}
                x={-0.5}
                y={-0.5}
                width={w}
                height={h}
                preserveAspectRatio="none"
              />
            )}
            {stroke.length > 0 && (
              <polyline
                points={stroke.join(' ')}
                fill="none"
                stroke={tool === 'keep' ? '#32e0ac' : '#f56b61'}
                strokeWidth={radius * 2}
                opacity=".6"
                strokeLinecap="round"
              />
            )}
            {brush && cursor && (
              <circle
                cx={cursor[0]}
                cy={cursor[1]}
                r={radius}
                stroke="white"
                fill="none"
                strokeWidth={2 / scale}
              />
            )}
            {points.length > 0 && (
              <>
                <polyline
                  points={points.join(' ')}
                  stroke="white"
                  strokeWidth={5 / scale}
                  fill="none"
                />
                <polyline
                  points={points.join(' ')}
                  stroke="#006d64"
                  strokeWidth={2 / scale}
                  fill="none"
                />
                {points.map(([x, y], i) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: Số thứ tự là nhãn điểm, hai điểm trùng nhau vẫn cần hai nhãn.
                  <g key={`${x},${y}-${i}`} transform={`translate(${x} ${y}) scale(${1 / scale})`}>
                    <circle r="6" stroke="white" strokeWidth="2" fill="#12272e" />
                    <text
                      y="-11"
                      textAnchor="middle"
                      stroke="white"
                      strokeWidth="3"
                      paintOrder="stroke"
                      fontWeight="bold"
                    >
                      {i + 1}
                    </text>
                  </g>
                ))}
              </>
            )}
          </g>
        </svg>
      </div>
      <div className="coords">
        {w} × {h} px ·{' '}
        {cursor
          ? `X ${cursor[0].toFixed(1)}  Y ${cursor[1].toFixed(1)}`
          : 'Giữ Space và kéo để di chuyển'}
      </div>
    </div>
  );
}
