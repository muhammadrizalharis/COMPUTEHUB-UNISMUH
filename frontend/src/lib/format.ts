import type { Status } from './types'

export const STATUS: Record<Status, { label: string; color: string }> = {
  waiting: { label: 'Menunggu', color: 'text-amber-300' },
  running: { label: 'Berjalan', color: 'text-sky-300' },
  done: { label: 'Selesai', color: 'text-emerald-300' },
  failed: { label: 'Gagal', color: 'text-rose-300' },
  cancelled: { label: 'Dibatalkan', color: 'text-slate-400' },
}

export function duration(seconds: number): string {
  if (seconds < 60) return `${Math.max(0, Math.round(seconds))} detik`
  const minutes = seconds / 60
  if (minutes < 60) return `${Math.round(minutes)} menit`
  return `${(minutes / 60).toLocaleString('id-ID', { maximumFractionDigits: 1 })} jam`
}

/** Server mengirim waktu UTC tanpa penanda zona. */
export function parseTime(value: string): Date {
  return new Date(`${value}Z`)
}

export function dateTime(value: string): string {
  return parseTime(value).toLocaleString('id-ID', { dateStyle: 'medium', timeStyle: 'short' })
}

export function shortDate(value: string): string {
  return new Date(value).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })
}

export function gigabytes(mb: number): string {
  return `${(mb / 1024).toLocaleString('id-ID', { maximumFractionDigits: 1 })} GB`
}
