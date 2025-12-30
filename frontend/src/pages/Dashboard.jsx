import { useState, useCallback } from 'react'
import { Row, Col, Card, Spinner, Alert, Button } from 'react-bootstrap'
import { analyticsAPI, filteredAnalyticsAPI } from '../services/api'
import FilterSidebar from '../components/FilterSidebar'
import { useFilters } from '../context/FilterContext'
import { useFilteredData } from '../hooks/useFilteredData'

function Dashboard() {
  const { filters } = useFilters()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState(null)

  const loadDashboard = useCallback(async () => {
    try {
      // Only show full loading on initial mount
      if (!data) {
        setLoading(true)
      } else {
        // On subsequent loads (filter changes), show subtle loading
        setRefreshing(true)
      }
      setError(null)
      
      // Check if filters are applied
      const hasFilters = filters && Object.keys(filters).some(key => {
        const value = filters[key]
        return value !== '' && value !== null && value !== undefined
      })
      
      // Use filtered endpoint if filters are present
      const result = hasFilters 
        ? await filteredAnalyticsAPI.getDashboard(filters)
        : await analyticsAPI.getDashboard()
      
      setData(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [filters, data])

  // Use filtered data hook - responds to filter changes
  useFilteredData(loadDashboard)

  const handleRefresh = () => {
    loadDashboard()
  }

  if (loading && !data) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </div>
    )
  }

  if (!data) return null

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  const formatNumber = (value) => {
    return new Intl.NumberFormat('en-US').format(value)
  }

  const kpiCards = [
    {
      title: 'Total Revenue',
      value: formatCurrency(data.total_revenue),
      variant: 'primary',
    },
    {
      title: 'Total Patients',
      value: formatNumber(data.total_patients),
      variant: 'info',
    },
    {
      title: 'Total Appointments',
      value: formatNumber(data.total_appointments),
      variant: 'success',
    },
    {
      title: 'No-Show Rate',
      value: `${data.no_show_rate.toFixed(2)}%`,
      variant: 'warning',
    },
    {
      title: 'Collection Rate',
      value: `${data.collection_rate.toFixed(2)}%`,
      variant: 'success',
    },
    {
      title: 'Total Doctors',
      value: formatNumber(data.total_doctors),
      variant: 'secondary',
    },
  ]

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h1 className="mb-0">Dashboard Overview</h1>
          <p className="text-muted mb-0">
            High-level summary of clinic performance including key metrics, financial status, and actionable insights.
          </p>
        </div>
        <Button variant="outline-primary" onClick={handleRefresh} disabled={refreshing || loading}>
          {refreshing || loading ? <Spinner size="sm" className="me-2" /> : '↻'} Refresh
        </Button>
      </div>

      <FilterSidebar enabledSections={['dates', 'patients', 'appointments', 'doctors', 'billing']} />

      {refreshing && (
        <Alert variant="info" className="mb-3">
          <Spinner size="sm" className="me-2" />
          Updating data with filters...
        </Alert>
      )}

      {error && (
        <Alert variant="danger" className="mb-4">
          <Alert.Heading>Error Loading Dashboard</Alert.Heading>
          <p>{error}</p>
        </Alert>
      )}

      <>
      <Row className="g-4 mb-4">
        {kpiCards.map((kpi, index) => (
          <Col key={index} xs={12} sm={6} lg={4}>
            <Card className="h-100 shadow-sm">
              <Card.Body>
                <div>
                  <Card.Title as="h6" className="text-muted mb-2">
                    {kpi.title}
                  </Card.Title>
                  <Card.Text as="h3" className={`text-${kpi.variant} mb-0`}>
                    {kpi.value}
                  </Card.Text>
                </div>
              </Card.Body>
            </Card>
          </Col>
        ))}
      </Row>

      <Row className="g-4 mb-4">
        <Col md={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Appointment Statistics
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <Row>
                <Col>
                  <div className="mb-3">
                    <small className="text-muted">Completed</small>
                    <div className="h4">{formatNumber(data.completed_appointments)}</div>
                  </div>
                </Col>
                <Col>
                  <div className="mb-3">
                    <small className="text-muted">No-Shows</small>
                    <div className="h4 text-warning">{formatNumber(data.no_show_appointments)}</div>
                  </div>
                </Col>
              </Row>
              <Row>
                <Col>
                  <div>
                    <small className="text-muted">Active Patients</small>
                    <div className="h4 text-success">{formatNumber(data.active_patients)}</div>
                  </div>
                </Col>
              </Row>
            </Card.Body>
          </Card>
        </Col>

        <Col md={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Financial Summary
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <div className="mb-3">
                <small className="text-muted">Total Collected</small>
                <div className="h4 text-success">{formatCurrency(data.total_collected)}</div>
              </div>
              <div className="mb-3">
                <small className="text-muted">Outstanding</small>
                <div className="h4 text-danger">{formatCurrency(data.total_outstanding)}</div>
              </div>
              <div>
                <small className="text-muted">Unique Diagnoses</small>
                <div className="h4">{formatNumber(data.unique_diagnoses)}</div>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
      </>
    </>
  )
}

export default Dashboard

