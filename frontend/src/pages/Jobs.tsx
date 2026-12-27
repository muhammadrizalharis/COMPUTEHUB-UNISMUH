import { useCallback, useState } from 'react'
import { JobForm } from '../components/JobForm'
import { JobList } from '../components/JobList'
import { JobLog } from '../components/JobLog'
import { Button, Card, Notice } from '../components/ui'
import { api } from '../lib/api'
import { useAction, useData } from '../lib/hooks'
import type { Job, User } from '../lib/types'

export function Jobs({ user }: { user: User }) {
  const { data: tasks } = useData(api.tasks)
  const { data: recent, error, reload } = useData(useCallback(() => api.jobs(), []), 1500)
  const [older, setOlder] = useState<Job[]>([])
  const [selected, setSelected] = useState<number | null>(null)
  const action = useAction()

  const known = new Set(recent?.map((job) => job.id))
  const jobs = [...(recent ?? []), ...older.filter((job) => !known.has(job.id))]

  const cancel = (id: number) => action.run(async () => {
    const changed = await api.cancel(id)
    setOlder((list) => list.map((job) => (job.id === id ? changed : job)))
    await reload()
  })
  const loadOlder = () => action.run(async () => {
    const next = await api.jobs(jobs.at(-1)?.id)
    setOlder((list) => [...list, ...next])
  })

  return (
    <>
      <Notice>{error || action.error}</Notice>
      <div className="grid items-start gap-5 md:grid-cols-[18rem_1fr]">
        <JobForm
          tasks={tasks ?? []}
          onSubmitted={(job) => {
            setSelected(job.id)
            void reload()
          }}
        />
        <Card title={user.role === 'admin' ? 'Job semua pengguna' : 'Job saya'}>
          {recent && (
            <JobList
              jobs={jobs}
              tasks={tasks ?? []}
              selected={selected}
              showOwner={user.role === 'admin'}
              onSelect={setSelected}
              onCancel={cancel}
            />
          )}
          {jobs.length >= 20 && (
            <Button variant="quiet" className="mt-3 w-full" disabled={action.busy} onClick={loadOlder}>
              Tampilkan yang lebih lama
            </Button>
          )}
        </Card>
      </div>
      {selected !== null && <JobLog key={selected} id={selected} />}
    </>
  )
}
