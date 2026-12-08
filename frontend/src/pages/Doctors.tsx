import { useCallback, useEffect, useMemo, useState } from 'react'
import { Clock, Languages, Search } from 'lucide-react'
import { apiGet } from '../lib/api'
import type { Department, Doctor, Slot } from '../types'
import { CardSkeletons, EmptyState, ErrorState, PageHeader } from '../components/StateViews'

function tomorrow(): string {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  return d.toISOString().slice(0, 10)
}

const initials = (name: string) =>
  name.replace('Dr. ', '').split(' ').map((p) => p[0]).slice(0, 2).join('')

function SlotPanel({ doctorId }: { doctorId: number }) {
  const [date, setDate] = useState(tomorrow())
  const [slots, setSlots] = useState<Slot[] | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    setSlots(null)
    setError('')
    apiGet<Slot[]>(`/api/v1/doctors/${doctorId}/slots?date=${date}`)
      .then(setSlots)
      .catch((e: Error) => setError(e.message))
  }, [doctorId, date])

  return (
    <div className="mt-4 border-t border-slate-100 pt-4">
      <input
        type="date"
        value={date}
        onChange={(e) => setDate(e.target.value)}
        className="mb-3 rounded-lg border border-slate-300 px-2 py-1 text-sm"
      />
      {error && <p className="text-sm text-red-600">{error}</p>}
      {!slots && !error && <p className="text-sm text-slate-500">Loading slots…</p>}
      {slots && slots.length === 0 && <p className="text-sm text-slate-500">No working hours on this day.</p>}
      <div className="flex flex-wrap gap-2">
        {slots?.map((s) => (
          <span
            key={s.start}
            className={`rounded-lg px-2 py-1 text-xs ${
              s.status === 'free' ? 'bg-teal-50 text-teal-700' : 'bg-slate-100 text-slate-400 line-through'
            }`}
          >
            {new Date(s.start).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Kolkata' })}
          </span>
        ))}
      </div>
    </div>
  )
}

export default function Doctors() {
  const [doctors, setDoctors] = useState<Doctor[] | null>(null)
  const [departments, setDepartments] = useState<Department[]>([])
  const [dept, setDept] = useState('')
  const [q, setQ] = useState('')
  const [error, setError] = useState('')
  const [open, setOpen] = useState<number | null>(null)

  const load = useCallback(() => {
    setError('')
    setDoctors(null)
    Promise.all([apiGet<Doctor[]>('/api/v1/doctors'), apiGet<Department[]>('/api/v1/departments')])
      .then(([d, deps]) => {
        setDoctors(d)
        setDepartments(deps)
      })
      .catch((e: Error) => setError(e.message))
  }, [])

  useEffect(load, [load])

  const shown = useMemo(() => {
    const needle = q.trim().toLowerCase()
    return (doctors ?? []).filter(
      (d) =>
        (!dept || String(d.department_id) === dept) &&
        (!needle || d.full_name.toLowerCase().includes(needle) || d.specialization.toLowerCase().includes(needle)),
    )
  }, [doctors, dept, q])

  return (
    <>
      <PageHeader title="Doctors" subtitle="Find a doctor and check availability" />
      <div className="mb-5 flex flex-wrap gap-3">
        <div className="relative min-w-60 flex-1">
          <Search className="absolute top-2.5 left-3 text-slate-400" size={16} />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search by name or specialization"
            className="w-full rounded-xl border border-slate-300 bg-white py-2 pr-3 pl-9 text-sm"
          />
        </div>
        <select
          value={dept}
          onChange={(e) => setDept(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All departments</option>
          {departments.map((d) => (
            <option key={d.id} value={d.id}>{d.name}</option>
          ))}
        </select>
      </div>

      {error && <ErrorState message={error} onRetry={load} />}
      {!error && !doctors && <CardSkeletons />}
      {doctors && shown.length === 0 && (
        <EmptyState title="No doctors match your search" hint="Try a different name or department." />
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {shown.map((d) => (
          <div key={d.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-full bg-teal-100 font-semibold text-teal-700">
                {initials(d.full_name)}
              </div>
              <div>
                <p className="font-medium">{d.full_name}</p>
                <span className="rounded-full bg-blue-50 px-2 py-0.5 text-xs text-blue-700">{d.specialization}</span>
              </div>
            </div>
            <div className="mt-4 space-y-1 text-sm text-slate-600">
              <p className="flex items-center gap-2"><Clock size={14} /> {d.experience_years ?? '—'} years experience</p>
              <p className="flex items-center gap-2"><Languages size={14} /> {d.languages.join(', ') || '—'}</p>
              <p>Consultation fee: <span className="font-medium text-slate-900">₹{Number(d.consultation_fee)}</span></p>
            </div>
            <button
              onClick={() => setOpen(open === d.id ? null : d.id)}
              className="mt-4 w-full rounded-xl border border-teal-600 px-3 py-2 text-sm font-medium text-teal-700 hover:bg-teal-50"
            >
              {open === d.id ? 'Hide availability' : 'View availability'}
            </button>
            {open === d.id && <SlotPanel doctorId={d.id} />}
          </div>
        ))}
      </div>
    </>
  )
}
