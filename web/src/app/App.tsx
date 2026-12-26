import { useMutation, useQuery } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { Library, Sources } from '../features/projects';
import { fetchHealth } from '../shared/api/client';
import { api, capabilities, explain, type Job, jobs } from '../shared/api/projects';
import { Icon } from '../shared/ui/Icon';
import './app.css';
import { Studio } from '../features/studio';

const tabs = [
  ['projects', 'Dự án', 'folder'],
  ['jobs', 'Tác vụ', 'jobs'],
  ['settings', 'Cài đặt', 'settings'],
] as const;
const status: Record<Job['status'], string> = {
  queued: 'Đang đợi',
  running: 'Đang dựng',
  validating: 'Đang kiểm tra',
  succeeded: 'Hoàn tất',
  failed: 'Thất bại',
  cancelling: 'Đang hủy',
  cancelled: 'Đã hủy',
  interrupted: 'Gián đoạn',
};
function Tasks() {
  const list = useQuery({ queryKey: ['jobs'], queryFn: jobs, refetchInterval: 2000 });
  const change = useMutation({
    mutationFn: (path: string) => api<Job>(path, 'POST'),
    onSuccess: () => list.refetch(),
  });
  return (
    <main className="page">
      <h1>Tác vụ</h1>
      {(list.error || change.error) && <p role="alert">{explain(list.error ?? change.error)}</p>}
      {list.data?.length === 0 && <p>Chưa có tác vụ nào.</p>}
      {list.data?.map((item) => (
        <div key={item.id} className="source">
          <a href={`#project/${item.projectId}`}>
            {item.type === 'build' ? 'Dựng mô hình' : 'Xuất GLB'}
          </a>
          {new Date(item.createdAt).toLocaleString('vi-VN')}
          <strong>{status[item.status]}</strong>
          {item.error?.message} {item.error?.action}
          {item.artifactId ? (
            <a href={`/api/v1/artifacts/${item.artifactId}/content`}>Tải GLB</a>
          ) : ['failed', 'interrupted', 'cancelled'].includes(item.status) ? (
            <button
              type="button"
              disabled={change.isPending}
              onClick={() => change.mutate(`/jobs/${item.id}/retry`)}
            >
              Thử lại
            </button>
          ) : (
            <button
              type="button"
              disabled={change.isPending || item.status === 'cancelling'}
              onClick={() => change.mutate(`/jobs/${item.id}/cancel`)}
            >
              Hủy
            </button>
          )}
        </div>
      ))}
    </main>
  );
}
function Settings() {
  const query = useQuery({ queryKey: ['capabilities'], queryFn: capabilities });
  return (
    <main className="page">
      <h1>Cài đặt</h1>
      <h2>Xử lý cục bộ</h2>
      <p>Ảnh và mô hình được xử lý trên CPU và lưu trên máy này.</p>
      {query.error && <p role="alert">{explain(query.error)}</p>}
      {query.data && (
        <>
          <p>
            Giới hạn mỗi ảnh · {query.data.maxBytes / 1048576} MiB ·{' '}
            {query.data.maxPixels / 1000000} triệu điểm ảnh
          </p>
          <h2>Gói nâng cao</h2>
          {query.data.engines.map((e) => (
            <div className="source" key={e.name}>
              <strong>{e.name.toUpperCase()}</strong>
              {e.reason}
            </div>
          ))}
        </>
      )}
      <button type="button" onClick={() => query.refetch()} disabled={query.isFetching}>
        Kiểm tra lại
      </button>
    </main>
  );
}
export function App() {
  const health = useQuery({ queryKey: ['health'], queryFn: fetchHealth, retry: false });
  const [hash, go] = useState(location.hash);
  useEffect(() => {
    const update = () => go(location.hash);
    window.addEventListener('hashchange', update);
    return () => window.removeEventListener('hashchange', update);
  }, []);
  const [page, id] = hash.slice(1).split('/');
  const active = page === 'jobs' || page === 'settings' ? page : 'projects';
  if (page === 'studio' && id) return <Studio key={id} id={id} />;
  return (
    <>
      <header>
        <div className="bar">
          <a className="logo" href="#projects" aria-label="ReForm 3D">
            <svg aria-hidden="true" viewBox="0 0 32 34" width="30" height="32">
              <path d="M16 1 31 9 16 17 1 9Z" fill="#28a897" />
              <path fill="#006d64" d="M1 12 14.5 19V33L1 25Z" />
              <path fill="#123e46" d="M17.5 19 31 12V25L17.5 33Z" />
            </svg>
            ReForm <b>3D</b>
          </a>
          <nav>
            {tabs.map(([k, label, icon]) => (
              <a key={k} href={`#${k}`} aria-current={k === active ? 'page' : undefined}>
                <Icon name={icon} />
                {label}
              </a>
            ))}
          </nav>
          {health.data && (
            <span className="connection" title={`Phiên bản ${health.data.version}`}>
              <i />
              Trên máy này<span className="sr">Đã kết nối. Phiên bản {health.data.version}.</span>
            </span>
          )}
        </div>
      </header>
      {health.isPending ? (
        <main className="page">Đang kết nối máy chủ cục bộ…</main>
      ) : health.isError ? (
        <main className="page">
          <p role="alert">
            Chưa kết nối được máy chủ cục bộ. Kiểm tra ứng dụng còn đang chạy rồi thử lại.
          </p>
          <button type="button" onClick={() => health.refetch()}>
            Thử lại
          </button>
        </main>
      ) : active === 'jobs' ? (
        <Tasks />
      ) : active === 'settings' ? (
        <Settings />
      ) : page === 'project' && id ? (
        <Sources key={id} id={id} />
      ) : (
        <Library />
      )}
    </>
  );
}
