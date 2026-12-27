import { useState, type FormEvent } from 'react'
import { Button, Card, Input, Notice } from '../components/ui'
import { api } from '../lib/api'
import { dateTime } from '../lib/format'
import { useAction } from '../lib/hooks'
import type { User } from '../lib/types'

export function Account({ user }: { user: User }) {
  const [saved, setSaved] = useState(false)
  const { busy, error, run } = useAction()

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const element = event.currentTarget
    const form = new FormData(element)
    const done = await run(() => api.changePassword(String(form.get('old')), String(form.get('new'))))
    setSaved(done)
    if (done) element.reset()
  }

  return (
    <div className="grid items-start gap-5 md:grid-cols-2">
      <Card title="Akun">
        <dl className="grid grid-cols-[8rem_1fr] gap-y-2 text-sm">
          <dt className="text-slate-400">Nama</dt><dd>{user.name}</dd>
          <dt className="text-slate-400">Nama pengguna</dt><dd>{user.username}</dd>
          <dt className="text-slate-400">Peran</dt><dd>{user.role === 'admin' ? 'Admin' : 'Pengguna'}</dd>
          <dt className="text-slate-400">Terdaftar</dt><dd>{dateTime(user.created_at)}</dd>
        </dl>
      </Card>
      <Card title="Ganti kata sandi">
        <form className="grid gap-3" onSubmit={submit} onChange={() => setSaved(false)}>
          <Input label="Kata sandi lama" name="old" type="password" autoComplete="current-password" required />
          <Input label="Kata sandi baru (minimal 10 huruf)" name="new" type="password" autoComplete="new-password" minLength={10} required />
          <Notice>{error}</Notice>
          <Notice tone="success">{saved && 'Kata sandi diganti. Perangkat lain sudah dikeluarkan.'}</Notice>
          <Button type="submit" disabled={busy}>Ganti kata sandi</Button>
        </form>
      </Card>
    </div>
  )
}
