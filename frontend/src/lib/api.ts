import type { AuditEntry, Job, JobDetail, NewJob, Overview, Policy, Role, Task, Usage, User } from './types'

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message)
  }
}

const FIELDS: Record<string, string> = {
  username: 'Nama pengguna harus 3–32 huruf kecil, angka, titik, atau tanda hubung.',
  name: 'Nama lengkap harus diawali huruf dan paling banyak 60 huruf.',
  password: 'Kata sandi harus 10–128 huruf.',
  new: 'Kata sandi baru harus 10–128 huruf.',
  size: 'Ukuran harus 1–10.',
}

function explain(detail: unknown, status: number): string {
  if (typeof detail === 'string') return detail
  const field = Array.isArray(detail) ? String(detail[0]?.loc?.at(-1)) : ''
  return FIELDS[field] ?? (status === 422 ? 'Isian belum benar.' : 'Server tidak merespons. Coba lagi.')
}

async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    headers: { 'X-Requested-With': 'computehub', ...(body !== undefined && { 'Content-Type': 'application/json' }) },
    body: method === 'GET' ? undefined : JSON.stringify(body ?? {}),
  }).catch(() => {
    throw new ApiError('Tidak bisa terhubung ke server.', 0)
  })
  if (!response.ok) {
    const { detail } = await response.json().catch(() => ({ detail: null }))
    throw new ApiError(explain(detail, response.status), response.status)
  }
  return response.status === 204 ? (undefined as T) : response.json()
}

export const api = {
  config: () => request<{ allow_registration: boolean }>('/auth/config'),
  me: () => request<User>('/auth/me'),
  login: (username: string, password: string) => request<User>('/auth/login', 'POST', { username, password }),
  register: (username: string, name: string, password: string) =>
    request<User>('/auth/register', 'POST', { username, name, password }),
  logout: () => request<void>('/auth/logout', 'POST'),
  changePassword: (old: string, next: string) => request<void>('/auth/password', 'POST', { old, new: next }),

  overview: () => request<Overview>('/overview'),
  tasks: () => request<Task[]>('/tasks'),
  jobs: (before?: number) => request<Job[]>(`/jobs?limit=20${before ? `&before=${before}` : ''}`),
  job: (id: number) => request<JobDetail>(`/jobs/${id}`),
  submit: (job: NewJob) => request<Job>('/jobs', 'POST', job),
  cancel: (id: number) => request<Job>(`/jobs/${id}/cancel`, 'POST'),

  usage: (days: number) => request<Usage>(`/reports/usage?days=${days}`),

  users: () => request<User[]>('/manage/users'),
  updateUser: (id: number, role: Role, active: boolean) => request<User>(`/manage/users/${id}`, 'PUT', { role, active }),
  policy: () => request<Policy>('/manage/policy'),
  updatePolicy: (policy: Policy) => request<Policy>('/manage/policy', 'PUT', policy),
  audit: () => request<AuditEntry[]>('/manage/audit'),
}
