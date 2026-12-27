import { useEffect, useState } from 'react'
import { Layout } from './components/Layout'
import { Notice } from './components/ui'
import { api, ApiError } from './lib/api'
import { useRoute } from './lib/hooks'
import type { User } from './lib/types'
import { Account } from './pages/Account'
import { Admin } from './pages/Admin'
import { Dashboard } from './pages/Dashboard'
import { Help } from './pages/Help'
import { Jobs } from './pages/Jobs'
import { Login } from './pages/Login'
import { Reports } from './pages/Reports'

function Page({ route, user }: { route: string; user: User }) {
  switch (route) {
    case '': return <Dashboard />
    case 'job': return <Jobs user={user} />
    case 'laporan': return <Reports user={user} />
    case 'akun': return <Account user={user} />
    case 'bantuan': return <Help />
    case 'admin': if (user.role === 'admin') return <Admin me={user} />
  }
  return <Notice>Halaman tidak ditemukan.</Notice>
}

export default function App() {
  const route = useRoute()
  // undefined: masih diperiksa; null: belum masuk
  const [user, setUser] = useState<User | null>()
  const [error, setError] = useState('')

  useEffect(() => {
    api.me().then(setUser, (e: ApiError) => (e.status === 401 ? setUser(null) : setError(e.message)))
  }, [])

  async function logout() {
    await api.logout().catch(() => undefined)
    location.hash = '/'
    setUser(null)
  }

  if (error) return <Notice>{error}</Notice>
  if (user === undefined) return null
  if (user === null) return <Login onSignedIn={setUser} />
  return (
    <Layout user={user} route={route} onLogout={logout}>
      <Page route={route} user={user} />
    </Layout>
  )
}
