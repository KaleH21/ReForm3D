import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import {
  api,
  explain,
  imageUrl,
  type Kind,
  type Project,
  projects,
  response,
} from '../../shared/api/projects';
import { Dialog } from '../../shared/ui/Dialog';
import { Icon } from '../../shared/ui/Icon';
import { Illustration } from './Illustration';
import { details, kinds, labels } from './kinds';

function Choices({ pick }: { pick: (kind: Kind) => void }) {
  return (
    <div className="choices">
      {kinds.map((kind) => (
        <button
          type="button"
          key={kind}
          aria-label={labels[kind]}
          className="choice"
          onClick={() => pick(kind)}
        >
          <span className="art">
            <Illustration kind={kind} />
          </span>
          <span className="copy">
            <strong>{labels[kind]}</strong>
            <span>{details[kind][0]}</span>
            <small>{details[kind][1]}</small>
          </span>
          <Icon name="arrow" />
        </button>
      ))}
    </div>
  );
}
type Mode = 'create' | 'rename' | 'delete' | 'choose';
function Management({
  mode,
  project,
  kind,
  back,
  initialName,
  close,
}: {
  mode: Mode;
  project?: Project;
  kind: Kind;
  initialName: string;
  back: (name: string) => void;
  close: () => void;
}) {
  const [name, setName] = useState(project?.name ?? initialName);
  const client = useQueryClient();
  const action = useMutation({
    mutationFn: async () => {
      if (!project) return projects.create({ name, kind });
      if (mode === 'delete') {
        await response(`/projects/${project.id}?confirm=true`, 'DELETE');
        return;
      }
      return api<Project>(`/projects/${project.id}`, 'PATCH', { name });
    },
    onSuccess: (p) => {
      client.invalidateQueries({ queryKey: ['projects'] });
      if (p && !project) location.hash = `project/${p.id}`;
      close();
    },
  });
  const deleting = mode === 'delete';
  return (
    <Dialog
      close={() => {
        if (!action.isPending) close();
      }}
      title={deleting ? 'Xóa dự án' : project ? 'Đổi tên dự án' : 'Tạo dự án'}
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!action.isPending) action.mutate();
        }}
      >
        {!project && (
          <div className="intro row">
            <Illustration kind={kind} />
            <div>
              <h3>{labels[kind]}</h3>
              <p>{details[kind][2]}</p>
            </div>
          </div>
        )}
        {deleting ? (
          <p>
            Xóa toàn bộ ảnh, bản nháp, phiên bản và kết quả của <b>{project?.name}</b> (
            {size(project?.sizeBytes ?? 0)}) trên máy này? Các tệp đã tải ra ngoài vẫn được giữ lại.
          </p>
        ) : (
          <label>
            Tên dự án
            <input
              value={name}
              required
              maxLength={160}
              placeholder="Ví dụ: Vòng đệm 40 mm"
              onChange={(e) => setName(e.target.value)}
            />
          </label>
        )}
        {action.error && <p role="alert">{explain(action.error)}</p>}
        <div className="row actions">
          <button
            type="button"
            disabled={action.isPending}
            onClick={project ? close : () => back(name)}
          >
            {deleting ? 'Giữ lại' : project ? 'Hủy' : 'Chọn lại loại'}
          </button>
          <button
            type="submit"
            className={deleting ? 'danger' : 'primary'}
            disabled={action.isPending || !name.trim()}
          >
            {deleting ? 'Xóa dự án' : project ? 'Lưu tên' : 'Tạo và nhập ảnh'}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
function size(bytes: number) {
  return `${(bytes / 1048576).toLocaleString('vi-VN', { maximumFractionDigits: 2 })} MB`;
}
function date(iso: string) {
  return new Date(iso).toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' });
}

export function Library() {
  const [q, search] = useState('');
  const [kind, filter] = useState('');
  const [offset, page] = useState(0);
  const [grid, setGrid] = useState(true);
  const [mode, show] = useState<Mode>();
  const [chosen, pick] = useState<Kind>('object');
  const [initialName, rememberName] = useState('');
  const [selected, select] = useState<Project>();
  const client = useQueryClient();
  const list = useQuery({
    queryKey: ['projects', q, kind, offset],
    queryFn: () =>
      projects.list(
        new URLSearchParams({ q, offset: String(offset), limit: '12', ...(kind ? { kind } : {}) }),
      ),
    retry: false,
  });
  const clone = useMutation({
    mutationFn: (id: string) => api<Project>(`/projects/${id}/duplicate`, 'POST'),
    onSuccess: () => client.invalidateQueries({ queryKey: ['projects'] }),
  });
  function choose(k: Kind) {
    pick(k);
    select(undefined);
    show('create');
  }
  const data = list.data;
  function manage(p: Project) {
    if (data?.readOnly) return null;
    return (
      <details className="menu">
        <summary aria-label={`Quản lý ${p.name}`}>•••</summary>
        <div>
          <button
            type="button"
            onClick={() => {
              select(p);
              show('rename');
            }}
          >
            Đổi tên
          </button>
          <button type="button" disabled={clone.isPending} onClick={() => clone.mutate(p.id)}>
            Nhân bản
          </button>
          <button
            type="button"
            className="remove"
            onClick={() => {
              select(p);
              show('delete');
            }}
          >
            Xóa dự án
          </button>
        </div>
      </details>
    );
  }
  return (
    <main className="page">
      <div className="row between heading">
        <h1>Dự án của tôi</h1>
        <button
          className="primary"
          type="button"
          disabled={!data || data.readOnly}
          onClick={() => {
            select(undefined);
            show('choose');
          }}
        >
          <Icon name="plus" />
          Tạo dự án
        </button>
      </div>
      <div className="row tools">
        <label className="search">
          <Icon name="search" />
          <input
            type="search"
            aria-label="Tìm kiếm dự án"
            value={q}
            onChange={(e) => {
              search(e.target.value);
              page(0);
            }}
            placeholder="Tìm kiếm dự án…"
          />
        </label>
        <select
          aria-label="Lọc loại dự án"
          value={kind}
          onChange={(e) => {
            filter(e.target.value);
            page(0);
          }}
        >
          <option value="">Tất cả loại</option>
          {kinds.map((k) => (
            <option value={k} key={k}>
              {labels[k]}
            </option>
          ))}
        </select>
        <div className="switch">
          {(['grid', 'list'] as const).map((key) => (
            <button
              type="button"
              key={key}
              title={key === 'grid' ? 'Dạng lưới' : 'Danh sách'}
              aria-pressed={grid === (key === 'grid')}
              onClick={() => setGrid(key === 'grid')}
            >
              <Icon name={key} />
            </button>
          ))}
        </div>
      </div>
      {data?.readOnly && (
        <p className="warning">
          Kho chỉ đọc. Kiểm tra dung lượng, quyền ghi và bản sao trước khi di trú.
        </p>
      )}
      {(list.error || clone.error) && <p role="alert">{explain(list.error ?? clone.error)}</p>}
      {list.isPending && <p role="status">Đang mở thư viện…</p>}
      {data &&
        data.total === 0 &&
        (!q && !kind && !data.readOnly ? (
          <section className="starter">
            <h2>Bạn muốn tạo mô hình gì?</h2>
            <p>Chọn loại phù hợp để bắt đầu dự án đầu tiên.</p>
            <Choices pick={choose} />
          </section>
        ) : (
          <p>
            Không tìm thấy dự án.{' '}
            <button
              type="button"
              onClick={() => {
                search('');
                filter('');
                page(0);
              }}
            >
              Xóa bộ lọc
            </button>
          </p>
        ))}
      {data &&
        data.total > 0 &&
        (grid ? (
          <div className="cards">
            {data.items.map((p) => {
              const first = p.draft.views?.[0];
              return (
                <article key={p.id}>
                  <a href={`#project/${p.id}`}>
                    <div className="cover">
                      {first ? (
                        <img loading="lazy" src={imageUrl(first.assetId)} alt="" />
                      ) : (
                        <Illustration kind={p.kind} />
                      )}
                    </div>
                    <h3>{p.name}</h3>
                    <p>
                      {labels[p.kind]} · {date(p.updatedAt)}
                    </p>
                  </a>
                  {manage(p)}
                </article>
              );
            })}
          </div>
        ) : (
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Tên dự án</th>
                  <th>Loại</th>
                  <th>Sửa gần đây</th>
                  <th>Dung lượng</th>
                  <th aria-label="Quản lý" />
                </tr>
              </thead>
              <tbody>
                {data.items.map((p) => (
                  <tr key={p.id}>
                    <td>
                      <a href={`#project/${p.id}`}>{p.name}</a>
                    </td>
                    <td>{labels[p.kind]}</td>
                    <td>{date(p.updatedAt)}</td>
                    <td>{size(p.sizeBytes)}</td>
                    <td>{manage(p)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))}
      {data && (data.total > 12 || offset > 0) && (
        <div className="row actions">
          <button type="button" disabled={!offset} onClick={() => page(offset - 12)}>
            Trước
          </button>
          {offset + 1}–{offset + data.items.length} / {data.total}
          <button
            type="button"
            disabled={offset + 12 >= data.total}
            onClick={() => page(offset + 12)}
          >
            Sau
          </button>
        </div>
      )}
      {mode === 'choose' && (
        <Dialog title="Chọn loại dự án" close={() => show(undefined)}>
          <Choices pick={choose} />
        </Dialog>
      )}
      {mode && mode !== 'choose' && (
        <Management
          mode={mode}
          kind={chosen}
          project={selected}
          initialName={initialName}
          close={() => {
            rememberName('');
            show(undefined);
          }}
          back={(value) => {
            rememberName(value);
            show('choose');
          }}
        />
      )}
    </main>
  );
}
