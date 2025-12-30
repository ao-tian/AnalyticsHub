import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for logging (optional)
api.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred'
    console.error('API Error:', message)
    return Promise.reject(new Error(message))
  }
)

// Analytics API endpoints
export const analyticsAPI = {
  // Dashboard
  getDashboard: () => api.get('/api/analytics/dashboard'),

  // No-Show Analytics
  getNoShowsByDay: () => api.get('/api/analytics/no-shows/by-day'),
  getNoShowTrends: () => api.get('/api/analytics/no-shows/trends'),
  getRepeatNoShowPatients: (minNoShows = 3) =>
    api.get('/api/analytics/no-shows/repeat-patients', {
      params: { min_no_shows: minNoShows },
    }),

  // Revenue Analytics
  getRevenueTrends: (days = 90) =>
    api.get('/api/analytics/revenue/trends', { params: { days } }),
  getRevenueByService: () => api.get('/api/analytics/revenue/by-service'),
  getRevenueByInsurance: () => api.get('/api/analytics/revenue/by-insurance'),
  getPaymentStatus: () => api.get('/api/analytics/revenue/payment-status'),

  // Patient Analytics
  getPatientCohorts: () => api.get('/api/analytics/patients/cohort-analysis'),
  getPatientLifetimeValue: (limit = 100) =>
    api.get('/api/analytics/patients/lifetime-value', { params: { limit } }),

  // Doctor Performance
  getDoctorPerformance: () => api.get('/api/analytics/doctors/performance'),
  getDoctorMonthlyStats: () => api.get('/api/analytics/doctors/monthly-stats'),

  // Clinical Analytics
  getTopDiagnoses: (limit = 20) =>
    api.get('/api/analytics/diagnoses/top', { params: { limit } }),
  getDiagnosisTrends: () => api.get('/api/analytics/diagnoses/trends'),
}

// Filtered Analytics API endpoints
export const filteredAnalyticsAPI = {
  getDashboard: (filters) =>
    api.post('/api/analytics/filtered/dashboard', { filters }),
  getNoShowsByDay: (filters) =>
    api.post('/api/analytics/filtered/no-shows/by-day', { filters }),
}

export default api

