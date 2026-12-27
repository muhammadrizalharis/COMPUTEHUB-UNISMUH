import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from 'react'
import { STATUS } from '../lib/format'
import type { Status } from '../lib/types'

const FIELD = 'w-full rounded-lg border border-line bg-ink px-3 py-2 text-slate-100 disabled:opacity-50'

export function Card({ title, action, children }: { title?: string; action?: ReactNode; children: ReactNode }) {
  return (
    <section className="min-w-0 rounded-xl border border-line bg-panel p-4">
      {(title || action) && (
        <div className="mb-3 flex items-center justify-between gap-3">
          <h2 className="font-semibold">{title}</h2>
          {action}
        </div>
      )}
      {children}
    </section>
  )
}

const VARIANTS = {
  primary: 'bg-brand font-semibold text-slate-950 hover:bg-sky-300',
  quiet: 'bg-line text-slate-100 hover:bg-slate-600',
}

export function Button({ variant = 'primary', className = '', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: keyof typeof VARIANTS
}) {
  return (
    <button
      type="button"
      className={`cursor-pointer rounded-lg px-3 py-2 text-sm disabled:cursor-wait disabled:opacity-50 ${VARIANTS[variant]} ${className}`}
      {...props}
    />
  )
}

export function Input({ label, ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string }) {
  return (
    <label className="grid gap-1 text-sm text-slate-300">
      {label}
      <input className={FIELD} {...props} />
    </label>
  )
}

export function Select({ label, children, ...props }: SelectHTMLAttributes<HTMLSelectElement> & { label: string }) {
  return (
    <label className="grid gap-1 text-sm text-slate-300">
      {label}
      <select className={FIELD} {...props}>{children}</select>
    </label>
  )
}

export function Notice({ tone = 'error', children }: { tone?: 'error' | 'success'; children: ReactNode }) {
  if (!children) return null
  const color = tone === 'error' ? 'bg-rose-950 text-rose-200' : 'bg-emerald-950 text-emerald-200'
  return <p role={tone === 'error' ? 'alert' : 'status'} className={`rounded-lg px-4 py-3 text-sm ${color}`}>{children}</p>
}

export function StatusLabel({ status }: { status: Status }) {
  return <span className={`shrink-0 text-sm ${STATUS[status].color}`}>{STATUS[status].label}</span>
}

export function Meter({ label, value, max }: { label: string; value: number; max: number }) {
  return (
    <progress
      aria-label={label}
      className="h-2.5 w-full overflow-hidden rounded-full accent-brand [&::-moz-progress-bar]:bg-brand [&::-webkit-progress-bar]:bg-line [&::-webkit-progress-value]:bg-brand"
      max={max}
      value={Math.min(value, max)}
    />
  )
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="py-6 text-center text-sm text-slate-400">{children}</p>
}
