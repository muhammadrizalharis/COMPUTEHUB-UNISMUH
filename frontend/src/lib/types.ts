export type Role = 'user' | 'admin'
export type Status = 'waiting' | 'running' | 'done' | 'failed' | 'cancelled'

export interface User {
  id: number
  username: string
  name: string
  role: Role
  active: boolean
  created_at: string
}

export interface Task {
  id: string
  title: string
  description: string
}

export interface Job {
  id: number
  owner: Pick<User, 'username' | 'name'>
  task: string
  size: number
  memory_mb: number
  status: Status
  gpu: number | null
  created_at: string
  started_at: string | null
  finished_at: string | null
  /** Perkiraan detik sampai job mulai; null bila tidak sedang menunggu. */
  starts_in: number | null
}

export type JobDetail = Job & { log: string }
export type NewJob = Pick<Job, 'task' | 'size' | 'memory_mb'>

export interface Gpu {
  index: number
  total_mb: number
  used_mb: number
  jobs: number
}

export interface Overview {
  gpus: Gpu[]
  waiting: number
  running: number
  quota: { used_minutes: number; daily_minutes: number; max_waiting: number; max_running: number }
}

export interface Usage {
  days: { date: string; seconds: number }[]
  users: { username: string; name: string; jobs: number; seconds: number }[]
}

export interface Policy {
  max_waiting: number
  max_running: number
  daily_gpu_minutes: number
}

export interface AuditEntry {
  id: number
  at: string
  actor: string
  action: string
  detail: string
}
