import { NavLink, Outlet } from 'react-router-dom'
import { Activity, BedDouble, CalendarDays, Stethoscope, Users } from 'lucide-react'

const nav = [
  { to: '/', label: 'Dashboard', icon: Activity, end: true },
  { to: '/doctors', label: 'Doctors', icon: Stethoscope },
  { to: '/patients', label: 'Patients', icon: Users },
  { to: '/appointments', label: 'Appointments', icon: CalendarDays },
  { to: '/beds', label: 'Beds', icon: BedDouble },
]

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `flex items-center gap-3 rounded-xl px-3 py-2 text-sm whitespace-nowrap ${
    isActive ? 'bg-teal-50 font-medium text-teal-700' : 'text-slate-600 hover:bg-slate-100'
  }`

export default function AppShell() {
  return (
    <div className="flex min-h-screen flex-col bg-slate-50 text-slate-900 md:flex-row">
      {/* Desktop sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-200 bg-white p-4 md:flex">
        <div className="mb-6 text-xl font-semibold text-teal-600">MediCore AI</div>
        <nav className="flex flex-col gap-1">
          {nav.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className={linkClass}>
              <Icon size={18} /> {label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {/* Mobile top bar */}
      <header className="border-b border-slate-200 bg-white p-3 md:hidden">
        <div className="mb-2 text-lg font-semibold text-teal-600">MediCore AI</div>
        <nav className="flex gap-1 overflow-x-auto">
          {nav.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className={linkClass}>
              <Icon size={16} /> {label}
            </NavLink>
          ))}
        </nav>
      </header>

      <main className="min-w-0 flex-1 p-4 md:p-8">
        <Outlet />
        <p className="mt-10 text-xs text-slate-500">
          Demo: synthetic data only. Clinical decision support / screening assistance only.
        </p>
      </main>
    </div>
  )
}
