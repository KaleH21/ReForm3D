import { useMutation, useQuery } from '@tanstack/react-query';
import { api, explain, type Job, jobs, type Project, type Spec } from '../../shared/api/projects';
import type { components } from '../../shared/api/schema';

type Revision = components['schemas']['Revision'];
type Props = {
  project: Project;
  version: number;
  dirty: boolean;
  ready: boolean;
  open: () => void;
  restore: (s: Spec) => void;
};
const pending = {
  queued: 'Đang đợi',
  running: 'Đang dựng',
  validating: 'Đang kiểm tra',
  cancelling: 'Đang hủy',
};
export function Build({ project, version, dirty, ready, open, restore }: Props) {
  const path = '/projects/' + project.id;
  const revisions = useQuery({
    queryKey: ['revisions', project.id, project.currentRevisionId],
    queryFn: () => api<Revision[]>(path + '/revisions'),
  });
  const list = useQuery({
    queryKey: ['jobs'],
    queryFn: jobs,
    refetchInterval: (q) => (q.state.data?.some((j) => j.status in pending) ? 750 : false),
  });
  const matching = new Set(
    revisions.data
      ?.filter((r) => JSON.stringify(r.spec) === JSON.stringify(project.draft))
      .map((r) => r.id),
  );
  const job =
    dirty || project.draftVersion !== version
      ? undefined
      : list.data?.find((j) => j.projectId === project.id && matching.has(j.revisionId));
  const action = useMutation({
    mutationFn: async (cancel?: string) => {
      if (cancel) return api<Job>('/jobs/' + cancel + '/cancel', 'POST');
      const rev = await api<Revision>(path + '/revisions', 'POST', { draftVersion: version });
      return api<Job>(path + '/jobs', 'POST', { revisionId: rev.id, type: 'build' });
    },
    onSettled: async () => {
      await Promise.all([list.refetch(), revisions.refetch()]);
    },
  });
  const error = action.error ?? list.error ?? revisions.error;
  return (
    <>
      {job?.status === 'succeeded' && job.artifactId ? (
        <div className="output">
          <b>Đã kiểm tra GLB</b>
          <a href={`/api/v1/artifacts/${job.artifactId}/content`}>Tải GLB</a>
        </div>
      ) : job &&
        (job.status === 'running' ||
          job.status === 'validating' ||
          job.status === 'queued' ||
          job.status === 'cancelling') ? (
        <div className="row" role="status">
          {pending[job.status]}
          <button
            type="button"
            disabled={action.isPending || job.status === 'cancelling'}
            onClick={() => action.mutate(job.id)}
          >
            Hủy
          </button>
        </div>
      ) : (
        <button
          type="button"
          className="primary"
          disabled={dirty || !ready || action.isPending}
          onClick={() => {
            open();
            action.mutate(undefined);
          }}
        >
          Dựng mô hình
        </button>
      )}
      {!ready && <p>Đặt tỷ lệ và nhập độ dày để xuất GLB.</p>}
      {error && <p role="alert">{explain(error)}</p>}
      {job?.error && (
        <p role="alert">
          {job.error.message} {job.error.action}
        </p>
      )}
      {!!revisions.data?.length && (
        <details>
          <summary>Phiên bản ({revisions.data.length})</summary>
          {revisions.data.map((r) => (
            <button
              key={r.id}
              type="button"
              disabled={dirty || matching.has(r.id)}
              onClick={() => restore(r.spec)}
            >
              Khôi phục #{r.seq} · {r.spec.recipe.thicknessMm ?? '—'} mm
            </button>
          ))}
        </details>
      )}
    </>
  );
}
