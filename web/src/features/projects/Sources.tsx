import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useRef, useState } from 'react';
import { explain, imageUrl, type Project, projects, type View } from '../../shared/api/projects';
import { Icon } from '../../shared/ui/Icon';
import { details, labels } from './kinds';

function ObjectGuide({
  views,
  method,
  choose,
}: {
  views: View[];
  method: string;
  choose: (value: string) => void;
}) {
  const inputs = views.filter((v) => v.role === 'build');
  const sides = new Set(inputs.map((v) => v.side));
  const hasSide = sides.has('left') || sides.has('right');
  return (
    <div className="source">
      <label>
        Dạng đồ vật
        <select value={method} onChange={(e) => choose(e.target.value)}>
          <option value="flat">Phẳng · vòng đệm, logo</option>
          <option value="round">Tròn xoay · bình, cốc</option>
          <option value="volume">Khối tự do · tượng</option>
          <option value="scan">Nhiều góc · quét bề mặt</option>
        </select>
      </label>
      <div style={{ flex: '1 1 320px' }} aria-live="polite">
        {method === 'flat' && (
          <>
            <b>Đùn theo đường viền</b>
            <p>
              Giữ lỗ trên ảnh chính diện rồi kéo thành khối dày đều. Kiểm tra tỷ lệ, độ dày, cạnh và
              mặt sau trước khi xuất.
            </p>
            {inputs.length !== 1 && (
              <p>Chọn đúng một ảnh dựng hình. Đặt các góc còn lại làm tham chiếu hoặc bề mặt.</p>
            )}
          </>
        )}
        {method === 'round' && (
          <>
            <b>Xoay biên dạng · đang phát triển</b>
            <p>
              Dùng ảnh chụp ngang để đặt trục, đường kính, đáy và lòng bình. Chỉ xoay thân cốc, tạo
              quai riêng theo đường tâm.
            </p>
          </>
        )}
        {method === 'volume' && (
          <>
            <b>Dựng cụm khối thủ công · đang phát triển</b>
            <p>
              {hasSide && sides.has('front')
                ? 'Căn ảnh trước và bên về cùng tỷ lệ.'
                : 'Ảnh dựng hiện thiếu chiều sâu. Thêm ảnh mặt trước và mặt bên cùng tỷ lệ.'}{' '}
              Đo bề sâu từng phần. Vùng khuất chỉ có thể ước lượng.
            </p>
          </>
        )}
        {method === 'scan' && (
          <>
            <b>Quét đa góc</b>
            <p>
              Chưa thể quét với bản hiện tại. Cần chuỗi ảnh chồng lấn quanh vật, ánh sáng ổn định,
              thước chuẩn và gói quét.
            </p>
          </>
        )}
        {inputs.length === 1 && (
          <p className="warning">
            Một ảnh dựng không đủ xác định chiều sâu hay tái tạo bề mặt 360°.
          </p>
        )}
      </div>
    </div>
  );
}

const sides = {
  front: 'Trước',
  back: 'Sau',
  left: 'Trái',
  right: 'Phải',
  top: 'Trên',
  bottom: 'Dưới',
  other: 'Góc khác',
};
const roles: Record<View['role'], string> = {
  build: 'Dựng hình',
  texture: 'Bề mặt',
  reference: 'Tham chiếu',
  check: 'Đối chứng',
};
const rotation = { 0: 90, 90: 180, 180: 270, 270: 0 } as const;
type Pending = { file: File; key: string; replace?: string; error?: string };

function useSources(project: Project) {
  const client = useQueryClient();
  const [busy, setBusy] = useState(false);
  const [failed, fail] = useState<Pending[]>([]);
  const [progress, setProgress] = useState('');
  const [error, setError] = useState('');
  const [consent, agree] = useState(false);
  const [retry, remember] = useState<View[]>();
  const views = project.draft.views ?? [];
  async function save(from: Project, next: View[]) {
    const build = from.draft.views?.find((v) => v.role === 'build');
    const target = next.find((v) => v.role === 'build');
    const reset = build?.assetId !== target?.assetId || build?.rotationDeg !== target?.rotationDeg;
    const updated = await projects.update(project.id, {
      draftVersion: from.draftVersion,
      spec: {
        ...from.draft,
        views: next,
        ...(reset ? { scale: { mode: 'relative' }, measurements: [] } : {}),
      },
    });
    client.setQueryData(['project', project.id], updated);
    client.invalidateQueries({ queryKey: ['projects'] });
    return updated;
  }
  async function edit(next: View[]) {
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      await save(project, next);
      remember(undefined);
    } catch (e) {
      setError(explain(e));
      remember(next);
    } finally {
      setBusy(false);
    }
  }
  async function upload(batch: Pending[]) {
    if (busy || !batch.length || (!consent && project.kind === 'character')) return;
    setBusy(true);
    setError('');
    let current = project;
    for (const [i, item] of batch.entries()) {
      setProgress(`Đang nhập ảnh ${i + 1} / ${batch.length}`);
      fail((items) => items.filter((x) => x.key !== item.key));
      try {
        const asset = await projects.upload(project.id, item.file, consent);
        const next = [...(current.draft.views ?? [])];
        const index = item.replace ? next.findIndex((v) => v.id === item.replace) : -1;
        const old = next[index];
        if (next.some((v) => v.assetId === asset.id && v !== old)) throw new Error('duplicate');
        const view: View = {
          id: old?.id ?? crypto.randomUUID(),
          assetId: asset.id,
          role: old?.role ?? (next.length ? 'reference' : 'build'),
          side: old?.side ?? (next.length ? 'other' : 'front'),
        };
        if (old) next[index] = view;
        else next.push(view);
        current = await save(current, next);
      } catch (e) {
        fail((items) => [
          ...items,
          {
            ...item,
            error:
              e instanceof Error && e.message === 'duplicate'
                ? 'Ảnh đã có trong dự án. Đổi vai trò tại hàng hiện có.'
                : explain(e),
          },
        ]);
      }
    }
    setBusy(false);
    setProgress('');
  }
  return {
    busy,
    failed,
    progress,
    error,
    consent,
    agree,
    views,
    edit,
    retry,
    upload,
    dismiss: (key: string) => fail((items) => items.filter((x) => x.key !== key)),
    files: (files: FileList | null, replace?: string) =>
      upload(Array.from(files ?? [], (file) => ({ file, key: crypto.randomUUID(), replace }))),
  };
}

function ImportPanel({ project }: { project: Project }) {
  const sources = useSources(project);
  const [method, choose] = useState('flat');
  const picker = useRef<HTMLInputElement>(null);
  const replace = useRef<HTMLInputElement>(null);
  const replacing = useRef<string | undefined>(undefined);
  const { busy, views, edit } = sources;
  const disabled = busy || !!sources.retry || (!sources.consent && project.kind === 'character');
  function change(index: number, patch: Partial<View>) {
    edit(
      views.map((v, i) =>
        i === index
          ? {
              ...v,
              ...patch,
              ...(patch.rotationDeg !== undefined
                ? {
                    crop: null,
                    plane: null,
                    edits: [],
                    homography: null,
                    inverseHomography: null,
                    landmarks: [],
                  }
                : {}),
            }
          : v,
      ),
    );
  }
  function move(index: number, to: number) {
    const next = [...views];
    const item = next.splice(index, 1)[0];
    if (item) {
      next.splice(to, 0, item);
      edit(next);
    }
  }
  return (
    <main className="page">
      <a href="#projects">← Thư viện dự án</a>
      <div className="row between heading">
        <div>
          <h1>{project.name}</h1>
          <p>{labels[project.kind]} · Ảnh nguồn</p>
        </div>
        <span role="status" className="saved">
          {busy
            ? sources.progress || 'Đang lưu…'
            : sources.error
              ? 'Chưa lưu'
              : `Đã lưu ${views.length} ảnh`}
        </span>
        {project.kind === 'object' &&
          method === 'flat' &&
          views.filter((v) => v.role === 'build').length === 1 && (
            <button
              type="button"
              className="primary"
              disabled={busy || !!sources.retry}
              onClick={() => {
                location.hash = `studio/${project.id}`;
              }}
            >
              Mở Studio
            </button>
          )}
      </div>
      {project.kind === 'object' && views.length ? (
        <ObjectGuide views={views} method={method} choose={choose} />
      ) : (
        <p>{details[project.kind][2]}</p>
      )}
      {project.kind === 'character' && (
        <label className="row">
          <input
            type="checkbox"
            checked={sources.consent}
            onChange={(e) => sources.agree(e.target.checked)}
          />
          Tôi có quyền sử dụng ảnh người trong dự án này.
        </label>
      )}
      <fieldset
        aria-label="Nhập nhiều ảnh"
        className="drop"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          if (!disabled) sources.files(e.dataTransfer.files);
        }}
      >
        <Icon name="upload" />
        <div>
          <h3>Kéo và thả ảnh vào đây</h3>
          <p>PNG, JPEG hoặc WebP · Tối đa 32 MiB và 40 triệu điểm ảnh mỗi tệp</p>
        </div>
        <input
          ref={picker}
          hidden
          type="file"
          multiple
          accept="image/png,image/jpeg,image/webp"
          onChange={(e) => {
            sources.files(e.target.files);
            e.target.value = '';
          }}
        />
        <input
          ref={replace}
          hidden
          type="file"
          accept="image/png,image/jpeg,image/webp"
          onChange={(e) => {
            sources.files(e.target.files, replacing.current);
            e.target.value = '';
          }}
        />
        <button
          type="button"
          className="primary"
          disabled={disabled}
          onClick={() => picker.current?.click()}
        >
          Chọn ảnh
        </button>
      </fieldset>
      {sources.error && (
        <div role="alert">
          {sources.error}{' '}
          {sources.retry && (
            <button type="button" onClick={() => sources.retry && edit(sources.retry)}>
              Thử lại
            </button>
          )}{' '}
          <button type="button" onClick={() => location.reload()}>
            Nạp lại
          </button>
        </div>
      )}
      {sources.failed.map((item) => (
        <div role="alert" className="row" key={item.key}>
          {item.file.name} · {item.error}
          <button type="button" disabled={disabled} onClick={() => sources.upload([item])}>
            Thử lại
          </button>
          <button type="button" onClick={() => sources.dismiss(item.key)}>
            Bỏ qua
          </button>
        </div>
      ))}
      {views.length > 0 && (
        <>
          <h2>Ảnh đã nhập ({views.length})</h2>
          {views.map((view, i) => (
            <fieldset disabled={busy || !!sources.retry} className="source" key={view.id}>
              <div className="photo">
                <img
                  src={imageUrl(view.assetId)}
                  alt={`Ảnh ${i + 1}`}
                  style={{ transform: `rotate(${view.rotationDeg ?? 0}deg)` }}
                />
              </div>
              <strong>Ảnh {i + 1}</strong>
              <label>
                Mặt
                <select
                  aria-label={`Mặt ảnh ${i + 1}`}
                  value={view.side}
                  onChange={(e) => change(i, { side: e.target.value })}
                >
                  {Object.entries(sides).map(([k, v]) => (
                    <option key={k} value={k}>
                      {v}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Vai trò
                <select
                  aria-label={`Vai trò ảnh ${i + 1}`}
                  value={view.role}
                  onChange={(e) => {
                    const role = Object.keys(roles).find(
                      (r): r is View['role'] => r === e.target.value,
                    );
                    if (role) change(i, { role });
                  }}
                >
                  {Object.entries(roles).map(([k, v]) => (
                    <option key={k} value={k}>
                      {v}
                    </option>
                  ))}
                </select>
              </label>
              <div className="row">
                <button type="button" disabled={!i} title="Đưa lên" onClick={() => move(i, i - 1)}>
                  ↑
                </button>
                <button
                  type="button"
                  disabled={i === views.length - 1}
                  title="Đưa xuống"
                  onClick={() => move(i, i + 1)}
                >
                  ↓
                </button>
                <button
                  type="button"
                  onClick={() => change(i, { rotationDeg: rotation[view.rotationDeg ?? 0] })}
                >
                  <Icon name="rotate" />
                  Xoay
                </button>
                <button
                  type="button"
                  disabled={disabled}
                  onClick={() => {
                    replacing.current = view.id;
                    replace.current?.click();
                  }}
                >
                  Thay
                </button>
                <button
                  type="button"
                  className="remove"
                  onClick={() => edit(views.filter((_, j) => j !== i))}
                >
                  Gỡ
                </button>
              </div>
            </fieldset>
          ))}
        </>
      )}
    </main>
  );
}
export function Sources({ id }: { id: string }) {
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
        <button type="button" onClick={() => query.refetch()}>
          Thử lại
        </button>
      </main>
    );
  return query.data ? (
    <ImportPanel project={query.data} />
  ) : (
    <main className="page">Đang mở dự án…</main>
  );
}
