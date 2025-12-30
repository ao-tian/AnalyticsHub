import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Container } from 'react-bootstrap'
import { FilterProvider } from './context/FilterContext'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import NoShowAnalytics from './pages/NoShowAnalytics'
import RevenueAnalytics from './pages/RevenueAnalytics'
import PatientAnalytics from './pages/PatientAnalytics'
import DoctorPerformance from './pages/DoctorPerformance'
import ClinicalAnalytics from './pages/ClinicalAnalytics'

function App() {
  return (
    <FilterProvider>
      <Router>
        <Layout>
          <Container fluid className="py-4">
            <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/no-shows" element={<NoShowAnalytics />} />
            <Route path="/revenue" element={<RevenueAnalytics />} />
            <Route path="/patients" element={<PatientAnalytics />} />
            <Route path="/doctors" element={<DoctorPerformance />} />
            <Route path="/diagnoses" element={<ClinicalAnalytics />} />
            </Routes>
          </Container>
        </Layout>
      </Router>
    </FilterProvider>
  )
}

export default App

