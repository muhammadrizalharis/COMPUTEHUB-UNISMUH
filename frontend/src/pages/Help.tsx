import { Card } from '../components/ui'

const QUESTIONS = [
  {
    q: 'Kenapa job saya belum mulai?',
    a: 'Job mulai bila ada GPU dengan memori yang cukup dan jatah berjalan Anda belum penuh. Perkiraan waktunya tertulis di bawah nama job.',
  },
  {
    q: 'Bagaimana memilih memori GPU?',
    a: 'Pilih yang paling kecil dulu. Semakin besar memori yang diminta, semakin lama menunggu tempat kosong.',
  },
  {
    q: 'Apakah orang lain bisa melihat job saya?',
    a: 'Tidak. Hanya Anda dan admin yang bisa membukanya.',
  },
  {
    q: 'Kapan jatah harian kembali penuh?',
    a: 'Setiap pukul 00.00 UTC, yaitu 08.00 WITA.',
  },
  {
    q: 'Bisakah menjalankan kode sendiri?',
    a: 'Tidak di edisi terbuka ini. Pilihannya terbatas pada pekerjaan bawaan supaya aman dijalankan di mana saja.',
  },
]

export function Help() {
  return (
    <Card title="Pertanyaan umum">
      {QUESTIONS.map(({ q, a }) => (
        <details key={q} className="border-t border-line py-3">
          <summary className="cursor-pointer font-medium">{q}</summary>
          <p className="mt-2 text-slate-300">{a}</p>
        </details>
      ))}
    </Card>
  )
}
