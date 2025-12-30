import { useState, useEffect } from 'react'
import { Row, Col, Card, Spinner, Alert, Form, Button } from 'react-bootstrap'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { analyticsAPI } from '../services/api'
import DataTable from '../components/DataTable'

function PatientAnalytics() {
  const [cohorts, setCohorts] = useState(null)
  const [lifetimeValue, setLifetimeValue] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [limit, setLimit] = useState(100)

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true)
        setError(null)
        const [cohortsData, ltvData] = await Promise.all([
          analyticsAPI.getPatientCohorts(),
          analyticsAPI.getPatientLifetimeValue(limit),
        ])
        setCohorts(cohortsData)
        setLifetimeValue(ltvData)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [limit])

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

  if (loading && !cohorts) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </div>
    )
  }

  if (!cohorts && !loading) return null

  // Group cohorts by cohort_month for retention chart
  const cohortGroups = {}
  cohorts?.forEach(cohort => {
    if (!cohortGroups[cohort.cohort_month]) {
      cohortGroups[cohort.cohort_month] = []
    }
    cohortGroups[cohort.cohort_month].push(cohort)
  })

  // Create chart data showing retention over time by months_since_cohort
  // Group by months_since_cohort and average retention across all cohorts
  const retentionByMonth = {}
  cohorts?.forEach(cohort => {
    const monthKey = Math.round(cohort.months_since_cohort)
    if (!retentionByMonth[monthKey]) {
      retentionByMonth[monthKey] = []
    }
    retentionByMonth[monthKey].push(cohort.retention_rate)
  })

  const cohortChartData = Object.keys(retentionByMonth)
    .map(key => Number(key))
    .sort((a, b) => a - b)
    .map(month => {
      const rates = retentionByMonth[month]
      const avgRetention = rates.reduce((sum, rate) => sum + rate, 0) / rates.length
      return {
        month: `Month ${month}`,
        monthsSinceCohort: month,
        retention: avgRetention,
      }
    })

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h1 className="mb-0">Patient Analytics</h1>
          <p className="text-muted mb-0">
            Patient lifetime value analysis shows total revenue per patient over their entire relationship with the clinic. 
            Cohort analysis tracks patient retention over time.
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

      <Card className="mb-4 shadow-sm">
        <Card.Body>
          <Row className="align-items-center">
            <Col md={4}>
              <Form.Label><strong>Top N Patients:</strong></Form.Label>
              <Form.Range
                min={10}
                max={1000}
                step={10}
                value={limit}
                onChange={(e) => setLimit(Number(e.target.value))}
              />
              <div className="text-center mt-2">
                <Form.Control
                  type="number"
                  min={10}
                  max={1000}
                  value={limit}
                  onChange={(e) => {
                    const val = Number(e.target.value)
                    if (val >= 10 && val <= 1000) setLimit(val)
                  }}
                  style={{ width: '100px', display: 'inline-block' }}
                />
                <span className="ms-2">patients</span>
              </div>
            </Col>
            <Col md={9}>
              <Form.Label className="me-2"><strong>Quick Select:</strong></Form.Label>
              <Button variant={limit === 50 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(50)}>Top 50</Button>
              <Button variant={limit === 100 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(100)}>Top 100</Button>
              <Button variant={limit === 250 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(250)}>Top 250</Button>
              <Button variant={limit === 500 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(500)}>Top 500</Button>
              <Button variant={limit === 1000 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(1000)}>Top 1000</Button>
              <Button variant={limit === 10000 ? 'primary' : 'outline-primary'} size="sm" onClick={() => setLimit(10000)}>All</Button>
            </Col>
          </Row>
        </Card.Body>
      </Card>

      <Row className="g-4 mb-4">
        <Col lg={12}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Patient Retention by Cohort
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={cohortChartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip formatter={(value) => `${value.toFixed(2)}%`} />
                  <Legend />
                  <Line type="monotone" dataKey="retention" stroke="#0d6efd" name="Average Retention Rate (%)" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
              <div className="mt-2 text-muted small">
                <p className="mb-0">Shows average patient retention rate over time across all cohorts. Month 0 = 100% (all patients active in their first month).</p>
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
                Top {limit} Patients by Lifetime Value
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(lifetimeValue, `patient_lifetime_value_${limit}.csv`)}
                disabled={!lifetimeValue || lifetimeValue.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <DataTable
                data={lifetimeValue}
                exportToCSV={exportToCSV}
                exportFilename={`patient_lifetime_value_${limit}.csv`}
                searchPlaceholder="Search by Patient ID only (e.g., 9452745294842)"
                searchKeys={['patient_id']}
                columns={[
                  {
                    key: 'revenue_rank',
                    label: 'Rank',
                    render: (value) => <strong>#{value}</strong>
                  },
                  { key: 'patient_id', label: 'Patient ID' },
                  { key: 'gender', label: 'Gender' },
                  { key: 'age_at_registration', label: 'Age' },
                  { key: 'visit_count', label: 'Visits' },
                  {
                    key: 'total_revenue',
                    label: 'Total Revenue',
                    render: (value) => <strong>{formatCurrency(value)}</strong>
                  },
                  {
                    key: 'total_paid',
                    label: 'Total Paid',
                    render: (value) => <span className="text-success">{formatCurrency(value)}</span>
                  },
                  { key: 'days_active', label: 'Days Active' },
                ]}
              />
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </>
  )
}

export default PatientAnalytics

