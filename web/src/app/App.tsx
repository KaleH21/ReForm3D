import { useQuery } from '@tanstack/react-query';
import { fetchHealth } from '../shared/api/client';

export function App() {
  const health = useQuery({ queryKey: ['health'], queryFn: fetchHealth });

  return (
    <main>
      <h1>ReForm 3D</h1>
      {health.isPending && <p role="status">Đang kết nối máy chủ cục bộ…</p>}
      {health.isSuccess && <p role="status">Đã kết nối. Phiên bản {health.data.version}.</p>}
      {health.isError && (
        <div role="alert">
          <p>Chưa kết nối được máy chủ cục bộ. Kiểm tra ứng dụng còn đang chạy rồi thử lại.</p>
          <button type="button" onClick={() => health.refetch()}>
            Thử lại
          </button>
        </div>
      )}
    </main>
  );
}
