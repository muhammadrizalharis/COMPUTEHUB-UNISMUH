import { useState, type FormEvent } from 'react'
import { Button, Card, Input, Notice, Select } from '../components/ui'
import { api } from '../lib/api'
import { dateTime } from '../lib/format'
import { useAction, useData } from '../lib/hooks'
import type { Policy, Role, User } from '../lib/types'

const LIMITS: { name: keyof Policy; label: string; max: number }[] = [
  { name: 'max_waiting', label: 'Job menunggu per orang', max: 100 },
  { name: 'max_running', label: 'Job berjalan per orang', max: 32 },
  { name: 'daily_gpu_minutes', label: 'Menit GPU per hari', max: 1440 },
]

function PolicyForm() {
  const { data, error } = useData(api.policy)
  const [saved, setSaved] = useState(false)
  const action = useAction()
  if (!data) return <Notice>{error}</Notice>

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const policy = Object.fromEntries(LIMITS.map(({ name }) => [name, Number(form.get(name))])) as unknown as Policy
    setSaved(await action.run(() => api.updatePolicy(policy)))
  }

  return (
    <form className="grid gap-3" onSubmit={submit} onChange={() => setSaved(false)}>
      <div className="grid gap-3 sm:grid-cols-3">
        {LIMITS.map(({ name, label, max }) => (
          <Input key={name} label={label} name={name} type="number" min={1} max={max} defaultValue={data[name]} required />
        ))}
      </div>
      <Notice>{action.error}</Notice>
      <Notice tone="success">{saved && 'Batas baru langsung berlaku.'}</Notice>
      <Button type="submit" className="justify-self-start" disabled={action.busy}>Simpan batas</Button>
    </form>
  )
}

function Users({ me }: { me: User }) {
  const { data, error, reload } = useData(api.users)
  const action = useAction()
  const change = (user: User, role: Role, active: boolean) => action.run(async () => {
    await api.updateUser(user.id, role, active)
    await reload()
  })
  return (
    <>
      <Notice>{error || action.error}</Notice>
      <ul className="divide-y divide-line">
        {data?.map((user) => (
          <li key={user.id} className="flex flex-wrap items-end gap-3 py-3">
            <p className="min-w-40 flex-1">
              {user.name} {user.id === me.id && '(Anda)'}
              <span className="block text-sm text-slate-400">{user.username} · sejak {dateTime(user.created_at)}</span>
            </p>
            <Select
              label={`Peran ${user.username}`}
              value={user.role}
              disabled={action.busy || user.id === me.id}
              onChange={(e) => change(user, e.target.value as Role, user.active)}
            >
              <option value="user">Pengguna</option>
              <option value="admin">Admin</option>
            </Select>
            <Button
              variant="quiet"
              disabled={action.busy || user.id === me.id}
              onClick={() => change(user, user.role, !user.active)}
            >
              {user.active ? 'Nonaktifkan' : 'Aktifkan'}
            </Button>
          </li>
        ))}
      </ul>
    </>
  )
}

function Audit() {
  const { data, error } = useData(api.audit, 10_000)
  return (
    <>
      <Notice>{error}</Notice>
      <ul className="max-h-96 divide-y divide-line overflow-auto text-sm">
        {data?.map((entry) => (
          <li key={entry.id} className="grid gap-x-4 py-2 sm:grid-cols-[11rem_1fr]">
            <span className="text-slate-400">{dateTime(entry.at)}</span>
            <span className="break-words">
              <b className="font-medium">{entry.actor}</b> {entry.action}
              {entry.detail && <span className="text-slate-400"> · {entry.detail}</span>}
            </span>
          </li>
        ))}
      </ul>
    </>
  )
}

export function Admin({ me }: { me: User }) {
  return (
    <>
      <Card title="Batas pemakaian"><PolicyForm /></Card>
      <Card title="Pengguna"><Users me={me} /></Card>
      <Card title="Catatan audit"><Audit /></Card>
    </>
  )
}
