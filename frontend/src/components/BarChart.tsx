interface Bar {
  label: string
  value: number
  text: string
}

/** Grafik batang sederhana. Nilainya juga tertulis, jadi tetap terbaca tanpa melihat batangnya. */
export function BarChart({ bars }: { bars: Bar[] }) {
  const highest = Math.max(...bars.map((bar) => bar.value), 1)
  return (
    <ul className="grid gap-2">
      {bars.map((bar) => (
        <li key={bar.label} className="grid grid-cols-[5rem_1fr_5rem] items-center gap-3 text-sm">
          <span className="truncate text-slate-300">{bar.label}</span>
          <span className="h-3 rounded-full bg-line">
            <span className="block h-full rounded-full bg-brand" style={{ width: `${(bar.value / highest) * 100}%` }} />
          </span>
          <span className="text-right text-slate-400">{bar.text}</span>
        </li>
      ))}
    </ul>
  )
}
