import { useState, type FormEvent } from 'react'
import { api } from '../lib/api'
import { gigabytes } from '../lib/format'
import { useAction } from '../lib/hooks'
import type { Job, Task } from '../lib/types'
import { Button, Card, Input, Notice, Select } from './ui'

const MEMORY = [1024, 2048, 4096, 8192]

export function JobForm({ tasks, onSubmitted }: { tasks: Task[]; onSubmitted: (job: Job) => void }) {
  const [task, setTask] = useState('')
  const { busy, error, run } = useAction()
  const chosen = tasks.find((item) => item.id === task) ?? tasks[0]

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    void run(async () => {
      onSubmitted(await api.submit({
        task: chosen.id,
        size: Number(form.get('size')),
        memory_mb: Number(form.get('memory_mb')),
      }))
    })
  }

  return (
    <Card title="Kirim job">
      <form className="grid gap-3" onSubmit={submit}>
        <Select label="Pekerjaan" value={chosen?.id ?? ''} onChange={(e) => setTask(e.target.value)}>
          {tasks.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
        </Select>
        <p className="text-sm text-slate-400">{chosen?.description}</p>
        <Input label="Ukuran (1–10)" name="size" type="number" min={1} max={10} defaultValue={3} required />
        <Select label="Memori GPU" name="memory_mb" defaultValue="2048">
          {MEMORY.map((mb) => <option key={mb} value={mb}>{gigabytes(mb)}</option>)}
        </Select>
        <Notice>{error}</Notice>
        <Button type="submit" disabled={busy || !chosen}>Masukkan ke antrean</Button>
      </form>
    </Card>
  )
}
