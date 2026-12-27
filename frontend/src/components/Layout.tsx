import type { ReactNode } from 'react'
import type { User } from '../lib/types'
import { Button } from './ui'

const PAGES = [
  { route: '', label: 'Dasbor' },
  { route: 'job', label: 'Job' },
  { route: 'laporan', label: 'Laporan' },
  { route: 'admin', label: 'Admin', adminOnly: true },
  { route: 'akun', label: 'Akun' },
  { route: 'bantuan', label: 'Bantuan' },
]

interface Props {
  user: User
  route: string
  onLogout: () => void
  children: ReactNode
}

export function Layout({ user, route, onLogout, children }: Props) {
  return (
    <div className="mx-auto grid max-w-5xl gap-5 px-4 py-6">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <a href="#/" className="text-2xl font-bold">
          ComputeHub <span className="text-brand">UNISMUH</span>
        </a>
        <div className="flex items-center gap-3 text-sm text-slate-300">
          {user.name}
          <Button variant="quiet" onClick={onLogout}>Keluar</Button>
        </div>
      </header>
      <nav aria-label="Menu utama" className="flex flex-wrap gap-1 border-b border-line pb-2">
        {PAGES.filter((page) => !page.adminOnly || user.role === 'admin').map((page) => (
          <a
            key={page.route}
            href={`#/${page.route}`}
            aria-current={route === page.route ? 'page' : undefined}
            className="rounded-lg px-3 py-1.5 text-sm text-slate-300 hover:bg-panel aria-[current]:bg-panel aria-[current]:text-brand"
          >
            {page.label}
          </a>
        ))}
      </nav>
      <main className="grid min-w-0 gap-5">{children}</main>
    </div>
  )
}
