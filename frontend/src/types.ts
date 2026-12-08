export interface Department {
  id: number
  name: string
  description: string | null
  floor: string | null
}

export interface Doctor {
  id: number
  full_name: string
  specialization: string
  department_id: number
  department: string
  experience_years: number | null
  consultation_fee: string
  languages: string[]
  bio: string | null
}

export interface Slot {
  start: string
  end: string
  status: 'free' | 'booked'
}
