import type { components } from './schema';

type Models = components['schemas'];
export type Project = Models['Project'];
export type Kind = Project['kind'];
export type View = Models['View'];
export type Job = Models['Job'];
export type Spec = Models['ProjectSpec'];

export class ApiError extends Error {
  constructor(
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}
export async function response(path: string, method = 'GET', body?: unknown) {
  const file = body instanceof File;
  const r = await fetch(`/api/v1${path}`, {
    method,
    headers: body
      ? { 'Content-Type': file ? 'application/octet-stream' : 'application/json' }
      : undefined,
    body: file ? body : JSON.stringify(body),
  });
  if (!r.ok) {
    const problem = await r.json().catch(() => null);
    throw new ApiError(
      problem?.code ?? 'HTTP',
      problem?.message
        ? [problem.message, problem.action].join(' ')
        : 'Không thể xử lý yêu cầu. Hãy thử lại.',
    );
  }
  return r;
}
export async function api<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const r = await response(path, method, body);
  return r.json();
}
export function explain(error: unknown) {
  return error instanceof ApiError
    ? error.message
    : 'Mất kết nối với máy chủ cục bộ. Kiểm tra ứng dụng rồi thử lại.';
}
export const projects = {
  list: (query: URLSearchParams) => api<Models['ProjectPage']>(`/projects?${query}`),
  get: (id: string) => api<Project>(`/projects/${id}`),
  create: (data: Models['CreateProject']) => api<Project>('/projects', 'POST', data),
  upload: (id: string, file: File, consent: boolean) =>
    api<Models['Asset']>(`/projects/${id}/assets?consent=${consent}`, 'POST', file),
  update: (id: string, data: Models['DraftUpdate']) =>
    api<Project>(`/projects/${id}/draft`, 'PUT', data),
};
export const imageUrl = (id: string, variant = 'thumb') =>
  `/api/v1/assets/${id}/content?variant=${variant}`;
export const capabilities = () => api<Models['Capabilities']>('/capabilities');
export const jobs = () => api<Job[]>('/jobs');
