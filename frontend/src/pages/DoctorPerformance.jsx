import { useState, useEffect } from 'react'
import { Row, Col, Card, Spinner, Alert, Button } from 'react-bootstrap'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { analyticsAPI } from '../services/api'
import DataTable from '../components/DataTable'
import DetailModal from '../components/DetailModal'

function DoctorPerformance() {
  const [performance, setPerformance] = useState(null)
  const [monthlyStats, setMonthlyStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedDoctor, setSelectedDoctor] = useState(null)
  const [showDoctorModal, setShowDoctorModal] = useState(false)

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true)
        setError(null)
        const [performanceData, monthlyData] = await Promise.all([
          analyticsAPI.getDoctorPerformance(),
          analyticsAPI.getDoctorMonthlyStats(),
        ])
        setPerformance(performanceData)
        setMonthlyStats(monthlyData)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [])

  const exportToCSV = (data, filename) => {
    if (!data || data.length === 0) return
    
    const headers = Object.keys(data[0])
    const csvContent = [
      headers.join(','),
      ...data.map(row => 
        headers.map(header => {
          const value = row[header]
          return typeof value === 'string' && value.includes(',') 
            ? `"${value}"` 
            : value
        }).join(',')
      )
    ].join('\n')
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const link = document.createElement('a')
    const url = URL.createObjectURL(blob)
    link.setAttribute('href', url)
    link.setAttribute('download', filename)
    link.style.visibility = 'hidden'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  if (loading && !performance) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </div>
    )
  }

  if (!performance && !loading) return null

  const chartData = performance?.map(doctor => ({
    name: doctor.doctor_name.split(' ').pop(), // Last name only
    fullName: doctor.doctor_name,
    revenue: doctor.total_revenue,
    patients: doctor.unique_patients,
    doctorData: doctor, // Store full doctor object for drill-down
  })) || []

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h1 className="mb-0">Doctor Performance</h1>
          <p className="text-muted mb-0">
            Compare doctor performance metrics including appointment volume, patient counts, revenue generation, 
            and no-show rates. Use this to identify top performers and areas for improvement.
          </p>
        </div>
        <Button variant="outline-primary" onClick={() => window.location.reload()} disabled={loading}>
          {loading ? <Spinner size="sm" className="me-2" /> : '↻'} Refresh
        </Button>
      </div>

      {error && (
        <Alert variant="danger" className="mb-4">
          <Alert.Heading>Error Loading Data</Alert.Heading>
          <p>{error}</p>
        </Alert>
      )}

      <Row className="g-4 mb-4">
        <Col lg={12}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Doctor Performance Comparison
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart 
                  data={chartData}
                  onClick={(data) => {
                    if (data && data.activePayload && data.activePayload[0]) {
                      const clickedData = data.activePayload[0].payload
                      if (clickedData.doctorData) {
                        setSelectedDoctor(clickedData.doctorData)
                        setShowDoctorModal(true)
                      }
                    }
                  }}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis yAxisId="left" orientation="left" stroke="#0d6efd" />
                  <YAxis yAxisId="right" orientation="right" stroke="#198754" />
                  <Tooltip />
                  <Legend />
                  <Bar 
                    yAxisId="left" 
                    dataKey="revenue" 
                    fill="#0d6efd" 
                    name="Revenue ($)"
                    style={{ cursor: 'pointer' }}
                  />
                  <Bar 
                    yAxisId="right" 
                    dataKey="patients" 
                    fill="#198754" 
                    name="Unique Patients"
                    style={{ cursor: 'pointer' }}
                  />
                </BarChart>
              </ResponsiveContainer>
              <div className="mt-2 text-muted small">
                <p className="mb-0">Click on a bar to view detailed performance metrics for that doctor.</p>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-4">
        <Col>
          <Card className="shadow-sm">
            <Card.Header className="d-flex justify-content-between align-items-center">
              <Card.Title as="h5" className="mb-0">
                Doctor Performance Rankings
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(performance, 'doctor_performance.csv')}
                disabled={!performance || performance.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <DataTable
                data={performance}
                exportToCSV={exportToCSV}
                exportFilename="doctor_performance.csv"
                searchPlaceholder="Search by Doctor Name..."
                searchKeys={['doctor_name']}
                columns={[
                  {
                    key: 'revenue_rank',
                    label: 'Rank',
                    render: (value) => <strong>#{value}</strong>
                  },
                  { key: 'doctor_name', label: 'Doctor' },
                  {
                    key: 'specialty',
                    label: 'Specialty',
                    render: (value) => value || 'N/A'
                  },
                  {
                    key: 'total_appointments',
                    label: 'Appointments',
                    render: (value) => value.toLocaleString()
                  },
                  {
                    key: 'completed_appointments',
                    label: 'Completed',
                    render: (value) => <span className="text-success">{value.toLocaleString()}</span>
                  },
                  {
                    key: 'no_shows',
                    label: 'No-Shows',
                    render: (value) => <span className="text-warning">{value.toLocaleString()}</span>
                  },
                  {
                    key: 'unique_patients',
                    label: 'Patients',
                    render: (value) => value.toLocaleString()
                  },
                  {
                    key: 'total_revenue',
                    label: 'Revenue',
                    render: (value) => <strong>{formatCurrency(value)}</strong>
                  },
                  {
                    key: 'no_show_rate',
                    label: 'No-Show Rate',
                    render: (value) => (
                      <span className={value > 20 ? 'text-danger' : 'text-success'}>
                        {value.toFixed(2)}%
                      </span>
                    )
                  },
                ]}
              />
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <DetailModal
        show={showDoctorModal}
        onHide={() => setShowDoctorModal(false)}
        title={`Doctor Details: ${selectedDoctor?.doctor_name || ''}`}
        data={selectedDoctor ? [selectedDoctor] : []}
        columns={[
          {
            key: 'doctor_name',
            label: 'Doctor',
            render: (value) => <strong>{value}</strong>
          },
          {
            key: 'specialty',
            label: 'Specialty',
            render: (value) => value || 'N/A'
          },
          {
            key: 'total_appointments',
            label: 'Total Appointments',
            render: (value) => value.toLocaleString()
          },
          {
            key: 'completed_appointments',
            label: 'Completed',
            render: (value) => <span className="text-success">{value.toLocaleString()}</span>
          },
          {
            key: 'no_shows',
            label: 'No-Shows',
            render: (value) => <span className="text-warning">{value.toLocaleString()}</span>
          },
          {
            key: 'unique_patients',
            label: 'Unique Patients',
            render: (value) => value.toLocaleString()
          },
          {
            key: 'total_revenue',
            label: 'Total Revenue',
            render: (value) => <strong>{formatCurrency(value)}</strong>
          },
          {
            key: 'total_collected',
            label: 'Total Collected',
            render: (value) => formatCurrency(value)
          },
          {
            key: 'no_show_rate',
            label: 'No-Show Rate',
            render: (value) => (
              <span className={value > 20 ? 'text-danger' : 'text-success'}>
                {value.toFixed(2)}%
              </span>
            )
          },
          {
            key: 'completion_rate',
            label: 'Completion Rate',
            render: (value) => <span className="text-success">{value.toFixed(2)}%</span>
          },
        ]}
      />
    </>
  )
}

export default DoctorPerformance

