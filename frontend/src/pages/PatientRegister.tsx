import { useState } from 'react'
import type { FormEvent } from 'react'
import { CheckCircle2 } from 'lucide-react'
import { PageHeader } from '../components/StateViews'

interface Form {
  full_name: string
  dob: string
  gender: string
  phone: string
  email: string
  blood_group: string
  address: string
  emergency_contact_name: string
  emergency_contact_phone: string
  consent_treatment: boolean
  consent_ai: boolean
}

const empty: Form = {
  full_name: '', dob: '', gender: '', phone: '', email: '', blood_group: '', address: '',
  emergency_contact_name: '', emergency_contact_phone: '', consent_treatment: false, consent_ai: false,
}

const PHONE = /^[6-9]\d{9}$/

function validate(f: Form): Partial<Record<keyof Form, string>> {
  const e: Partial<Record<keyof Form, string>> = {}
  if (f.full_name.trim().length < 2) e.full_name = 'Enter the patient’s full name'
  if (!f.dob) e.dob = 'Date of birth is required'
  else if (new Date(f.dob) > new Date()) e.dob = 'Date of birth cannot be in the future'
  if (!f.gender) e.gender = 'Select a gender'
  if (!PHONE.test(f.phone)) e.phone = 'Enter a 10-digit mobile number starting with 6–9'
  if (f.email && !/^\S+@\S+\.\S+$/.test(f.email)) e.email = 'Enter a valid email address'
  if (f.emergency_contact_phone && !PHONE.test(f.emergency_contact_phone)) e.emergency_contact_phone = 'Enter a valid 10-digit number'
  if (!f.consent_treatment) e.consent_treatment = 'Consent to treatment records is required'
  return e
}

const input = 'w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm'

export default function PatientRegister() {
  const [form, setForm] = useState<Form>(empty)
  const [errors, setErrors] = useState<Partial<Record<keyof Form, string>>>({})
  const [done, setDone] = useState(false)

  const set = <K extends keyof Form>(k: K, v: Form[K]) => setForm((p) => ({ ...p, [k]: v }))

  const submit = (ev: FormEvent) => {
    ev.preventDefault()
    const e = validate(form)
    setErrors(e)
    if (Object.keys(e).length === 0) setDone(true) // Day 3: POST /api/v1/patients once login/RBAC exists
  }

  const field = (label: string, k: keyof Form, children: React.ReactNode) => (
    <label className="block">
      <span className="mb-1 block text-sm font-medium">{label}</span>
      {children}
      {errors[k] && <span className="mt-1 block text-xs text-red-600">{errors[k]}</span>}
    </label>
  )

  if (done)
    return (
      <>
        <PageHeader title="Register patient" />
        <div className="flex flex-col items-center rounded-2xl border border-green-200 bg-green-50 p-10 text-center">
          <CheckCircle2 className="mb-3 text-green-600" size={36} />
          <p className="font-medium text-green-800">Form validated</p>
          <p className="mt-1 text-sm text-green-700">
            Saving to the database is switched on in Day 3, once login and role checks exist.
          </p>
          <button onClick={() => { setForm(empty); setDone(false) }} className="mt-4 rounded-xl bg-teal-600 px-4 py-2 text-sm text-white">
            Register another
          </button>
        </div>
      </>
    )

  return (
    <>
      <PageHeader title="Register patient" subtitle="Use synthetic details only. Never enter a real person’s data." />
      <form onSubmit={submit} noValidate className="max-w-3xl space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="grid gap-4 sm:grid-cols-2">
          {field('Full name *', 'full_name', <input className={input} value={form.full_name} onChange={(e) => set('full_name', e.target.value)} />)}
          {field('Date of birth *', 'dob', <input type="date" className={input} value={form.dob} onChange={(e) => set('dob', e.target.value)} />)}
          {field('Gender *', 'gender', (
            <select className={input} value={form.gender} onChange={(e) => set('gender', e.target.value)}>
              <option value="">Select…</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option>
            </select>
          ))}
          {field('Mobile number *', 'phone', <input className={input} inputMode="numeric" maxLength={10} value={form.phone} onChange={(e) => set('phone', e.target.value)} />)}
          {field('Email', 'email', <input type="email" className={input} value={form.email} onChange={(e) => set('email', e.target.value)} />)}
          {field('Blood group', 'blood_group', (
            <select className={input} value={form.blood_group} onChange={(e) => set('blood_group', e.target.value)}>
              <option value="">Unknown</option>
              {['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'].map((b) => <option key={b}>{b}</option>)}
            </select>
          ))}
          {field('Emergency contact name', 'emergency_contact_name', <input className={input} value={form.emergency_contact_name} onChange={(e) => set('emergency_contact_name', e.target.value)} />)}
          {field('Emergency contact phone', 'emergency_contact_phone', <input className={input} inputMode="numeric" maxLength={10} value={form.emergency_contact_phone} onChange={(e) => set('emergency_contact_phone', e.target.value)} />)}
        </div>
        {field('Address', 'address', <textarea rows={2} className={input} value={form.address} onChange={(e) => set('address', e.target.value)} />)}

        <fieldset className="rounded-xl bg-slate-50 p-4">
          <legend className="px-1 text-sm font-medium">Consent</legend>
          <label className="mt-1 flex items-start gap-2 text-sm">
            <input type="checkbox" className="mt-1" checked={form.consent_treatment} onChange={(e) => set('consent_treatment', e.target.checked)} />
            I consent to my health information being recorded for treatment. *
          </label>
          {errors.consent_treatment && <p className="ml-6 text-xs text-red-600">{errors.consent_treatment}</p>}
          <label className="mt-2 flex items-start gap-2 text-sm">
            <input type="checkbox" className="mt-1" checked={form.consent_ai} onChange={(e) => set('consent_ai', e.target.checked)} />
            I agree to use the AI assistant (optional). It gives screening assistance only, never a diagnosis.
          </label>
        </fieldset>

        <button type="submit" className="rounded-xl bg-teal-600 px-5 py-2 text-sm font-medium text-white hover:bg-teal-700">
          Register patient
        </button>
      </form>
    </>
  )
}
