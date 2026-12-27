import { Card, Meter, Notice } from '../components/ui'
import { api } from '../lib/api'
import { gigabytes } from '../lib/format'
import { useData } from '../lib/hooks'

export function Dashboard() {
  const { data, error } = useData(api.overview, 2000)
  if (!data) return <Notice>{error}</Notice>
  const { quota } = data
  return (
    <>
      <Notice>{error}</Notice>
      <div className="grid gap-5 sm:grid-cols-2">
        {data.gpus.map((gpu) => (
          <Card key={gpu.index} title={`GPU ${gpu.index}`}>
            <Meter label={`Memori GPU ${gpu.index}`} value={gpu.used_mb} max={gpu.total_mb} />
            <p className="mt-2 text-sm text-slate-400">
              {gigabytes(gpu.used_mb)} dari {gigabytes(gpu.total_mb)} terpakai · {gpu.jobs} job
            </p>
          </Card>
        ))}
        <Card title="Antrean">
          <p className="text-3xl font-bold">{data.waiting}</p>
          <p className="text-sm text-slate-400">job menunggu, {data.running} sedang berjalan</p>
        </Card>
        <Card title="Jatah Anda hari ini">
          <Meter label="Jatah GPU hari ini" value={quota.used_minutes} max={quota.daily_minutes} />
          <p className="mt-2 text-sm text-slate-400">
            {quota.used_minutes.toLocaleString('id-ID')} dari {quota.daily_minutes} menit · paling banyak{' '}
            {quota.max_running} job berjalan dan {quota.max_waiting} menunggu
          </p>
        </Card>
      </div>
    </>
  )
}
