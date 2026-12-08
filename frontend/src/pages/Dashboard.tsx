import { useEffect, useState } from 'react'
import { PageHeader } from '../components/StateViews'

type ApiState = 'checking' | 'connected' | 'offline'

export default function Dashboard() {
  const [api, setApi] = useState<ApiState>('checking')

  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_URL}/health`)
      .then((r) => setApi(r.ok ? 'connected' : 'offline'))
      .catch(() => setApi('offline'))
  }, [])

  const color =
    api === 'connected' ? 'text-green-600' : api === 'offline' ? 'text-red-600' : 'text-amber-600'

  return (
    <>
      <PageHeader title="Dashboard" subtitle="Hospital overview (live numbers arrive in Week 3)" />
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        API status: <span className={`font-medium ${color}`}>{api}</span>
      </div>
    </>
  )
}
