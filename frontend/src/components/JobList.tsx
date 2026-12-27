import { duration } from '../lib/format'
import type { Job, Task } from '../lib/types'
import { Button, Empty, StatusLabel } from './ui'

interface Props {
  jobs: Job[]
  tasks: Task[]
  selected: number | null
  showOwner: boolean
  onSelect: (id: number) => void
  onCancel: (id: number) => void
}

function summary(job: Job, showOwner: boolean): string {
  const parts = [showOwner && job.owner.name, job.gpu !== null && `GPU ${job.gpu}`]
  if (job.status === 'waiting') {
    parts.push(job.starts_in === null ? 'menunggu giliran' : `mulai ±${duration(job.starts_in)} lagi`)
  }
  return parts.filter(Boolean).join(' · ')
}

export function JobList({ jobs, tasks, selected, showOwner, onSelect, onCancel }: Props) {
  if (jobs.length === 0) return <Empty>Belum ada job. Kirim yang pertama lewat formulir.</Empty>
  const title = (id: string) => tasks.find((task) => task.id === id)?.title ?? id
  return (
    <ul className="divide-y divide-line">
      {jobs.map((job) => (
        <li key={job.id} className="flex items-center gap-3 py-2.5">
          <button
            type="button"
            aria-pressed={job.id === selected}
            className="group grid min-w-0 flex-1 cursor-pointer text-left"
            onClick={() => onSelect(job.id)}
          >
            <span className="break-words font-medium group-hover:text-brand group-aria-pressed:text-brand">
              #{job.id} {title(job.task)}
            </span>
            <span className="text-sm text-slate-400">{summary(job, showOwner)}</span>
          </button>
          <StatusLabel status={job.status} />
          {(job.status === 'waiting' || job.status === 'running') && (
            <Button variant="quiet" aria-label={`Batalkan job ${job.id}`} onClick={() => onCancel(job.id)}>Batalkan</Button>
          )}
        </li>
      ))}
    </ul>
  )
}
