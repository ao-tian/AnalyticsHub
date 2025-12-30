import { useEffect, useState, useRef } from 'react'
import { Row, Col, Card, Spinner, Alert, Button, Table } from 'react-bootstrap'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts'
import { analyticsAPI, filteredAnalyticsAPI } from '../services/api'
import DetailModal from '../components/DetailModal'
import FilterSidebar from '../components/FilterSidebar'
import { useFilters } from '../context/FilterContext'

function NoShowAnalytics() {
  const { filters, generatedSQL } = useFilters()
  const [byDay, setByDay] = useState(null)
  const [trends, setTrends] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState(null)
  const [selectedDay, setSelectedDay] = useState(null)
  const [showDayModal, setShowDayModal] = useState(false)
  const [queryInfo, setQueryInfo] = useState(null)
  const filtersRef = useRef(null)

  useEffect(() => {
    const currentFilters = JSON.stringify(filters)
    // Only reload if filters actually changed (initial load or filter change)
    if (filtersRef.current === null || filtersRef.current !== currentFilters) {
      filtersRef.current = currentFilters
      loadData()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters])

  const loadData = async () => {
    try {
      // Only show full loading on initial mount
      if (!byDay) {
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
      
      if (hasFilters) {
        // Use filtered endpoint
        try {
          const filteredData = await filteredAnalyticsAPI.getNoShowsByDay(filters)
          setByDay(filteredData)
          setQueryInfo({ filtered: true, sql: generatedSQL })
        } catch (filterErr) {
          console.error('Filtered query error:', filterErr)
          // Fallback to regular endpoint
          const [byDayData] = await Promise.all([
            analyticsAPI.getNoShowsByDay(),
          ])
          setByDay(byDayData)
          setQueryInfo({ filtered: false })
        }
      } else {
        // Use regular endpoint
        const [byDayData, trendsData] = await Promise.all([
          analyticsAPI.getNoShowsByDay(),
          analyticsAPI.getNoShowTrends(),
        ])
        setByDay(byDayData)
        setTrends(trendsData)
        setQueryInfo({ filtered: false })
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  const handleRefresh = () => {
    loadData()
  }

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

  if (loading && !byDay) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </div>
    )
  }

  if (!byDay && !loading) return null

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h1 className="mb-0">No-Show Analytics</h1>
          <p className="text-muted mb-0">
            Track appointment no-shows - patients who schedule appointments but don't show up. 
            Monitor no-show rates by day of week and over time to identify patterns and improve scheduling.
          </p>
        </div>
        <Button variant="outline-primary" onClick={handleRefresh} disabled={refreshing || loading}>
          {refreshing || loading ? <Spinner size="sm" className="me-2" /> : '↻'} Refresh
        </Button>
      </div>

      <FilterSidebar enabledSections={['dates', 'patients', 'appointments', 'doctors']} />

      {refreshing && (
        <Alert variant="info" className="mb-3">
          <Spinner size="sm" className="me-2" />
          Updating data with filters...
        </Alert>
      )}

      {error && (
        <Alert variant="danger" className="mb-4">
          <Alert.Heading>Error Loading Data</Alert.Heading>
          <p>{error}</p>
        </Alert>
      )}

      {queryInfo?.filtered && queryInfo?.sql && (
        <Card className="mb-4 shadow-sm border-info">
          <Card.Header className="bg-info text-white">
            <Card.Title as="h6" className="mb-0">Applied SQL Query</Card.Title>
          </Card.Header>
          <Card.Body>
            <pre style={{ margin: 0, fontSize: '0.85rem', backgroundColor: '#f8f9fa', padding: '10px', borderRadius: '4px' }}>
              {queryInfo.sql}
            </pre>
          </Card.Body>
        </Card>
      )}

      <Row className="g-4 mb-4">
        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                No-Show Rate by Day of Week
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart 
                  data={byDay}
                  onClick={(data) => {
                    if (data && data.activePayload && data.activePayload[0]) {
                      const clickedDay = data.activePayload[0].payload
                      setSelectedDay(clickedDay)
                      setShowDayModal(true)
                    }
                  }}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="day_name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar 
                    dataKey="no_show_rate" 
                    fill="#ffc107" 
                    name="No-Show Rate (%)"
                    style={{ cursor: 'pointer' }}
                  />
                </BarChart>
              </ResponsiveContainer>
              <div className="mt-2 text-muted small">
                <p className="mb-0">Click on a bar to view detailed statistics for that day.</p>
              </div>
            </Card.Body>
          </Card>
        </Col>

        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                No-Show Trends by Month
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="no_show_rate" stroke="#dc3545" name="No-Show Rate (%)" />
                </LineChart>
              </ResponsiveContainer>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-4">
        <Col>
          <Card className="shadow-sm">
            <Card.Header className="d-flex justify-content-between align-items-center">
              <Card.Title as="h5" className="mb-0">
                No-Show Statistics by Day
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(byDay, 'no_show_by_day.csv')}
                disabled={!byDay || byDay.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <Table striped bordered hover responsive>
                <thead>
                  <tr>
                    <th>Day</th>
                    <th>No-Shows</th>
                    <th>Total Appointments</th>
                    <th>No-Show Rate</th>
                  </tr>
                </thead>
                <tbody>
                  {byDay?.map((day, index) => (
                    <tr key={index}>
                      <td>{day.day_name}</td>
                      <td>{day.no_shows.toLocaleString()}</td>
                      <td>{day.total_appointments.toLocaleString()}</td>
                      <td>
                        <strong className={day.no_show_rate > 20 ? 'text-danger' : 'text-success'}>
                          {day.no_show_rate.toFixed(2)}%
                        </strong>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <DetailModal
        show={showDayModal}
        onHide={() => setShowDayModal(false)}
        title={`No-Show Details: ${selectedDay?.day_name || ''}`}
        data={selectedDay ? [selectedDay] : []}
        columns={[
          { key: 'day_name', label: 'Day' },
          {
            key: 'no_shows',
            label: 'No-Shows',
            render: (value) => value.toLocaleString()
          },
          {
            key: 'total_appointments',
            label: 'Total Appointments',
            render: (value) => value.toLocaleString()
          },
          {
            key: 'no_show_rate',
            label: 'No-Show Rate',
            render: (value) => (
              <strong className={value > 20 ? 'text-danger' : 'text-success'}>
                {value.toFixed(2)}%
              </strong>
            )
          },
        ]}
      />
    </>
  )
}

export default NoShowAnalytics

