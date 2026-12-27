import { useCallback, useState } from 'react'
import { BarChart } from '../components/BarChart'
import { Card, Empty, Notice, Select } from '../components/ui'
import { api } from '../lib/api'
import { duration, shortDate } from '../lib/format'
import { useData } from '../lib/hooks'
import type { User } from '../lib/types'

export function Reports({ user }: { user: User }) {
  const [days, setDays] = useState(7)
  const { data, error } = useData(useCallback(() => api.usage(days), [days]))
  const admin = user.role === 'admin'
  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <Select label="Rentang" value={days} onChange={(e) => setDays(Number(e.target.value))}>
          {[7, 14, 30].map((n) => <option key={n} value={n}>{n} hari terakhir</option>)}
        </Select>
        {admin && (
          <a className="rounded-lg bg-line px-3 py-2 text-sm hover:bg-slate-600" href={`/api/reports/usage.csv?days=${days}`} download>
            Unduh CSV
          </a>
        )}
      </div>
      <Notice>{error}</Notice>
      {data && (
        <>
          <Card title="Waktu GPU per hari">
            <BarChart bars={data.days.map((day) => ({
              label: shortDate(day.date),
              value: day.seconds,
              text: duration(day.seconds),
            }))} />
          </Card>
          <Card title={admin ? 'Pemakaian per pengguna' : 'Pemakaian saya'}>
            {data.users.length === 0 ? <Empty>Belum ada pemakaian pada rentang ini.</Empty> : (
              <table className="w-full text-left text-sm">
                <thead className="text-slate-400">
                  <tr><th className="py-2">Nama</th><th>Job</th><th>Waktu GPU</th></tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {data.users.map((row) => (
                    <tr key={row.username}>
                      <td className="py-2">{row.name}</td>
                      <td>{row.jobs}</td>
                      <td>{duration(row.seconds)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </Card>
        </>
      )}
    </>
  )
}
