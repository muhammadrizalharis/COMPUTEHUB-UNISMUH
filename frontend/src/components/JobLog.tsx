import { useCallback } from 'react'
import { api } from '../lib/api'
import { dateTime, duration, gigabytes, parseTime } from '../lib/format'
import { useData } from '../lib/hooks'
import { Card, Notice, StatusLabel } from './ui'

export function JobLog({ id }: { id: number }) {
  const { data: job, error } = useData(useCallback(() => api.job(id), [id]), 1000)
  if (error) return <Notice>{error}</Notice>
  if (!job) return null
  const seconds = job.started_at && job.finished_at
    ? (parseTime(job.finished_at).getTime() - parseTime(job.started_at).getTime()) / 1000
    : null
  return (
    <Card title={`Log job #${job.id}`} action={<StatusLabel status={job.status} />}>
      <p className="mb-3 text-sm text-slate-400">
        Dikirim {dateTime(job.created_at)} · ukuran {job.size} · {gigabytes(job.memory_mb)}
        {seconds !== null && ` · berjalan ${duration(seconds)}`}
      </p>
      <pre className="max-h-96 overflow-auto rounded-lg bg-ink p-3 text-sm whitespace-pre-wrap">
        {job.log || 'Belum ada keluaran.'}
      </pre>
    </Card>
  )
}
