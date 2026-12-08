import { Route, Routes } from 'react-router-dom'
import AppShell from './components/AppShell'
import ComingSoon from './pages/ComingSoon'
import Dashboard from './pages/Dashboard'
import Doctors from './pages/Doctors'
import PatientRegister from './pages/PatientRegister'

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<Dashboard />} />
        <Route path="doctors" element={<Doctors />} />
        <Route path="patients" element={<PatientRegister />} />
        <Route path="appointments" element={<ComingSoon title="Appointments" />} />
        <Route path="beds" element={<ComingSoon title="Beds" />} />
        <Route path="*" element={<ComingSoon title="Page not found" />} />
      </Route>
    </Routes>
  )
}
