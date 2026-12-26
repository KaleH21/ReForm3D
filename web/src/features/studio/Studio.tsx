import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import {
  api,
  explain,
  imageUrl,
  type Project,
  projects,
  type Spec,
  type View,
} from '../../shared/api/projects';
import { displayLength, readLength } from '../../shared/lib/length';
import { Build } from './Build';
import { Calibration, Coordinates, Crop, Rectify } from './Calibration';
import type { Point } from './coordinates';
import { Model } from './Model';
import { type Edit, type Mask, Stage, type Tool, toolNames, tools } from './Stage';
import { useDraft } from './useDraft';
import './studio.css';

function maskRequest(id: string, view: View) {
  return api<Mask>(`/projects/${id}/tools/mask`, 'POST', view);
}
function Editor({ project }: { project: Project }) {
  const draft = useDraft(project);
  const client = useQueryClient();
  const [mode, display] = useState('Ảnh gốc');
  const [split, divide] = useState(50);
  const { spec, change } = draft;
  const view = spec.views?.find((v) => v.role === 'build');
  const [tool, select] = useState<Tool>('measure');
  const [points, place] = useState<Point[]>(spec.scale.segment ?? []);
  const [radius, brush] = useState(16);
  const [showMask, overlay] = useState(true);
  const [panel, showPanel] = useState<'sources' | 'settings' | 'none'>('settings');
  const [message, notify] = useState('');
  const query = useQuery({
    queryKey: ['mask', project.id, view],
    queryFn: () => (view ? maskRequest(project.id, view) : Promise.reject()),
    enabled: !!view,
    staleTime: Infinity,
    gcTime: 10000,
    retry: false,
    placeholderData: (previous) => previous,
  });
  const mask = query.data;
  const transform = useMutation({
    mutationFn: (data: { source: View; original: Spec }) => maskRequest(project.id, data.source),
    onSuccess: (result, { source, original }) => {
      const updated = {
        ...source,
        homography: result.imageFromOriented,
        inverseHomography: result.orientedFromImage,
      };
      change({
        ...original,
        views: original.views?.map((v) => (v.id === source.id ? updated : v)),
        scale: { mode: 'relative' },
        measurements: [],
      });
      place([]);
    },
  });
  if (!view || spec.views?.filter((v) => v.role === 'build').length !== 1)
    return (
      <main className="page">
        <a href={`#project/${project.id}`}>Chọn một ảnh dựng hình</a>
      </main>
    );
  const current = view;
  function replace(patch: Partial<View>) {
    change({
      ...spec,
      views: spec.views?.map((v) =>
        v.id === current.id ? { ...v, ...patch, maskSha256: null } : v,
      ),
    });
  }
  function action(edit: Edit) {
    replace({ edits: [...(current.edits ?? []), edit] });
    place([]);
    overlay(true);
  }
  function apply(stroke: Point[]) {
    if (tool === 'pan' || tool === 'rectify' || tool === 'measure') return;
    action({ action: tool, points: stroke, radiusPx: radius });
  }
  function add(p: Point) {
    if (tool === 'pan') return;
    if (tool === 'keep' || tool === 'erase' || tool === 'fill' || tool === 'remove') {
      apply([p]);
      return;
    }
    const count = tool === 'rectify' ? 4 : tool === 'polygon' || tool === 'cut' ? 4096 : 2;
    const next = points.length >= count ? [p] : [...points, p];
    if (tool === 'grab' && next.length === 2) apply(next);
    else place(next);
  }
  function switchTool(value: Tool) {
    select(value);
    place(value === 'measure' ? (spec.scale.segment ?? []) : []);
    showPanel('settings');
  }
  function frame(source: View) {
    transform.mutate({ source, original: spec });
  }
  function history(redo = false) {
    draft.undo(redo);
    place([]);
    transform.reset();
  }
  const polygon = tool === 'polygon' || tool === 'cut';
  const scale = spec.scale.mmPerPx;
  const preset = spec.recipe.thicknessMm;
  const backs = spec.views?.filter((v) => v.side === 'back' && v.role === 'texture') ?? [];
  const back = backs[0];
  const ambiguous = backs.length > 1 || back?.assetId === view.assetId;
  return (
    <main className="studio">
      <div className="studioHead row">
        <button
          type="button"
          disabled={draft.dirty}
          onClick={() => {
            location.hash = `#project/${project.id}`;
          }}
        >
          ← Nguồn
        </button>
        <h1 title={project.name}>{project.name}</h1>
        <span role="status">{draft.error ? 'Lưu lỗi' : draft.dirty ? 'Đang lưu…' : 'Đã lưu'}</span>
        <button
          type="button"
          title="Ctrl + Z"
          disabled={!draft.canUndo || transform.isPending}
          onClick={() => history()}
        >
          Hoàn tác
        </button>
        <button
          type="button"
          title="Ctrl + Shift + Z"
          disabled={!draft.canRedo || transform.isPending}
          onClick={() => history(true)}
        >
          Làm lại
        </button>
        <button
          type="button"
          className="primary"
          disabled={draft.dirty || transform.isPending}
          onClick={async () => {
            try {
              await api(`/projects/${project.id}/revisions`, 'POST', {
                draftVersion: draft.version,
              });
              notify('Đã lưu phiên bản');
              await client.invalidateQueries({ queryKey: ['revisions', project.id] });
              await client.invalidateQueries({ queryKey: ['project', project.id] });
            } catch (e) {
              notify(explain(e));
            }
          }}
        >
          Lưu phiên bản
        </button>
      </div>
      {draft.error && (
        <div className="saveError row" role="alert">
          {draft.error}
          <button type="button" onClick={draft.retry}>
            Thử lại
          </button>
          {draft.conflict && (
            <button type="button" onClick={draft.branch}>
              Lưu thành bản riêng
            </button>
          )}
        </div>
      )}
      <div className="smallTabs row">
        <button type="button" onClick={() => showPanel(panel === 'sources' ? 'none' : 'sources')}>
          Nguồn
        </button>
        <button type="button" onClick={() => showPanel('none')}>
          Ảnh
        </button>
        <button type="button" onClick={() => showPanel(panel === 'settings' ? 'none' : 'settings')}>
          Công cụ
        </button>
      </div>
      <div className={`desk ${panel}`}>
        <aside className="sourcesPanel">
          <h2>Nguồn ảnh</h2>
          {spec.views?.map((v, i) => (
            <div className={`srcItem ${v === view ? 'chosen' : ''}`} key={v.id}>
              <img alt="" width="52" height="52" src={imageUrl(v.assetId)} />
              <div>
                <b>Ảnh {i + 1}</b>
                <p>
                  {
                    {
                      build: 'Dựng hình',
                      reference: 'Tham chiếu',
                      texture: 'Bề mặt',
                      check: 'Đối chứng',
                    }[v.role]
                  }
                </p>
              </div>
            </div>
          ))}
          <h2>Đường viền</h2>
          {mask && (
            <>
              <p>
                {mask.regions} vùng · {mask.holes} lỗ
              </p>
              <label className="row">
                <input
                  type="checkbox"
                  checked={showMask}
                  onChange={(e) => overlay(e.target.checked)}
                />
                Hiện mặt nạ
              </label>
              <h2>Kiểm tra nguồn</h2>
              <p>Độ nét Laplacian {mask.sharpness.toFixed(1)}</p>
              <p>Vùng gần trắng {mask.highlightsPercent.toFixed(1)}%</p>
              <small>Vùng trắng có thể là nền. Kiểm tra lại các cạnh bị mất.</small>
            </>
          )}
        </aside>
        <div className="center">
          <div className="row modes">
            {['Ảnh gốc', 'Mô hình', 'Chia đôi'].map((m) => (
              <button type="button" key={m} aria-pressed={m === mode} onClick={() => display(m)}>
                {m}
              </button>
            ))}
            {mode === 'Chia đôi' && (
              <input
                aria-label="Tỷ lệ chia"
                type="range"
                min="30"
                max="70"
                value={split}
                onChange={(e) => divide(+e.target.value)}
              />
            )}
          </div>
          <div className="panes">
            <div
              hidden={mode === 'Mô hình'}
              style={{ width: mode === 'Chia đôi' ? split + '%' : '100%' }}
            >
              {mask && (
                <Stage
                  key={JSON.stringify([view.crop, view.plane])}
                  mask={mask}
                  tool={tool}
                  radius={radius}
                  points={points}
                  add={add}
                  apply={apply}
                  reset={() => place([])}
                  showMask={showMask}
                />
              )}
              {query.isFetching && <span className="wait">Đang cập nhật…</span>}
              {query.error && (
                <div className="wait" role="alert">
                  {explain(query.error)}{' '}
                  <button type="button" onClick={() => query.refetch()}>
                    Thử lại
                  </button>
                </div>
              )}
            </div>
            {mode !== 'Ảnh gốc' && (
              <div style={{ flex: 1 }}>
                <Model
                  id={project.id}
                  dirty={draft.dirty}
                  version={draft.version}
                  ready={!!preset}
                  relative={!scale}
                />
              </div>
            )}
          </div>
        </div>
        <aside className="settingsPanel">
          <fieldset disabled={transform.isPending}>
            <div className="shape">
              <h2>Khối đùn</h2>
              <label>
                Độ dày (mm)
                <input
                  key={preset}
                  inputMode="decimal"
                  defaultValue={preset ?? ''}
                  placeholder="Nhập độ dày"
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') e.currentTarget.blur();
                  }}
                  onBlur={(e) => {
                    const value = readLength(e.target.value, 'mm');
                    if (value && value !== preset)
                      change({
                        ...spec,
                        recipe: { ...spec.recipe, method: 'extrude', thicknessMm: value },
                      });
                    else e.target.value = String(preset ?? '');
                    notify(value ? '' : 'Độ dày phải là số dương.');
                  }}
                />
              </label>
              <label className="row edgeColor">
                Màu cạnh · ước lượng
                <input
                  type="color"
                  value={spec.recipe.sideColor ?? '#6e6e6e'}
                  onChange={(e) =>
                    change({ ...spec, recipe: { ...spec.recipe, sideColor: e.target.value } })
                  }
                />
              </label>
              {ambiguous ? (
                <p role="alert">Chọn đúng một ảnh bề mặt Sau riêng trong Nguồn.</p>
              ) : back ? (
                <p>
                  Mặt sau · Ảnh {(spec.views?.indexOf(back) ?? 0) + 1}. Căn theo viền, lật ngang.
                  Kiểm tra dấu phía trên ở góc Mặt sau.
                </p>
              ) : (
                <p className="warning">
                  Mặt sau · Màu xám ước lượng. Để dùng ảnh, chọn Sau và Bề mặt trong Nguồn.
                </p>
              )}
              <Build
                project={project}
                dirty={draft.dirty}
                version={draft.version}
                ready={!!(!ambiguous && scale && preset && !mask?.issue && mask?.regions)}
                open={() => display('Mô hình')}
                restore={(s) => {
                  change(s);
                  place([]);
                }}
              />
            </div>
            <h2>Công cụ ảnh</h2>
            <div className="toolgrid">
              {toolNames.map((k) => (
                <button
                  key={k}
                  type="button"
                  aria-pressed={tool === k}
                  onClick={() => switchTool(k)}
                >
                  {tools[k]}
                </button>
              ))}
            </div>
            <h2>{tools[tool]}</h2>
            {mask && tool !== 'pan' && <Coordinates mask={mask} add={add} />}
            {points.length > 0 && (
              <div className="row">
                <span>{points.length} điểm</span>
                <button type="button" onClick={() => place([])}>
                  Xóa điểm
                </button>
              </div>
            )}
            {tool === 'measure' && <Calibration points={points} spec={spec} change={change} />}
            {tool === 'rectify' && <Rectify points={points} view={view} apply={frame} />}
            {(tool === 'keep' || tool === 'erase') && (
              <label>
                Bán kính cọ · {radius} px
                <input
                  type="range"
                  min="1"
                  max="128"
                  value={radius}
                  onChange={(e) => brush(+e.target.value)}
                />
              </label>
            )}
            {polygon && (
              <button type="button" disabled={points.length < 3} onClick={() => apply(points)}>
                Khép đa giác
              </button>
            )}
            {tool === 'grab' && (
              <p>Chọn hai góc đối diện của khung bao vật. Tối đa 4 triệu điểm ảnh.</p>
            )}
            {tool === 'pan' && <p>Kéo ảnh hoặc dùng các phím mũi tên. Nhấn F để vừa khung.</p>}
            {transform.error && <p role="alert">{explain(transform.error)}</p>}
            {mask?.issue && <p className="warning">{mask.issue}</p>}
            {mask && <Crop key={JSON.stringify(view.crop)} view={view} mask={mask} apply={frame} />}
            <details open>
              <summary>Tách nền</summary>
              <label>
                Phương pháp
                <select
                  value={view.segmentation ?? 'auto'}
                  onChange={(e) => {
                    const mode = e.target.value;
                    if (mode === 'auto' || mode === 'alpha' || mode === 'threshold')
                      replace({ segmentation: mode });
                  }}
                >
                  <option value="auto">Tự động</option>
                  <option value="threshold">Ngưỡng sáng</option>
                  <option value="alpha">Kênh alpha</option>
                </select>
              </label>
              {view.segmentation === 'threshold' && (
                <label>
                  Ngưỡng · {view.threshold ?? 128}
                  <input
                    type="range"
                    min="0"
                    max="255"
                    value={view.threshold ?? 128}
                    onChange={(e) => replace({ threshold: +e.target.value })}
                  />
                </label>
              )}
              <div className="row">
                <button type="button" onClick={() => action({ action: 'invert' })}>
                  Đảo mặt nạ
                </button>
                <button
                  type="button"
                  onClick={() => replace({ edits: [], segmentation: 'auto', threshold: null })}
                >
                  Đặt lại
                </button>
              </div>
            </details>
          </fieldset>
        </aside>
      </div>
      <footer className="row">
        <b>CPU</b>
        <span>{scale ? `${displayLength(scale, 'mm')} mm/px` : 'Đang dùng tỷ lệ tương đối'}</span>
        {preset && <span>Dày {preset} mm</span>}
        <span>{message}</span>
      </footer>
    </main>
  );
}
export function Studio({ id }: { id: string }) {
  const query = useQuery({
    queryKey: ['project', id],
    queryFn: () => projects.get(id),
    refetchOnWindowFocus: false,
    retry: false,
  });
  if (query.error)
    return (
      <main className="page">
        <p role="alert">{explain(query.error)}</p>
        <a href="#projects">Dự án</a>
      </main>
    );
  return query.data ? (
    <Editor project={query.data} />
  ) : (
    <main className="page">Đang mở Studio…</main>
  );
}
