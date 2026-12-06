import { useEffect, useState } from 'react'
import { Activity, BedDouble, CalendarDays, Users } from 'lucide-react'

const nav = [
  { label: 'Dashboard', icon: Activity },
  { label: 'Patients', icon: Users },
  { label: 'Appointments', icon: CalendarDays },
  { label: 'Beds', icon: BedDouble },
]

type ApiState = 'checking' | 'connected' | 'offline'

export default function App() {
  const [api, setApi] = useState<ApiState>('checking')

  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_URL}/health`)
      .then((r) => setApi(r.ok ? 'connected' : 'offline'))
      .catch(() => setApi('offline'))
  }, [])

  const color =
    api === 'connected' ? 'text-green-600' : api === 'offline' ? 'text-red-600' : 'text-amber-600'

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white p-4 md:flex">
        <div className="mb-6 text-xl font-semibold text-teal-600">MediCore AI</div>
        {nav.map(({ label, icon: Icon }) => (
          <a
            key={label}
            className="mb-1 flex cursor-pointer items-center gap-3 rounded-xl px-3 py-2 text-sm hover:bg-teal-50"
          >
            <Icon size={18} /> {label}
          </a>
        ))}
      </aside>
      <main className="flex-1 p-6">
        <h1 className="mb-4 text-2xl font-semibold">Dashboard</h1>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          API status: <span className={`font-medium ${color}`}>{api}</span>
        </div>
        <p className="mt-4 text-xs text-slate-500">
          Demo: synthetic data only. Clinical decision support / screening assistance only.
        </p>
      </main>
    </div>
  )
}
