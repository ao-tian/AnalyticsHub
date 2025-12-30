import { useState, useEffect } from 'react'
import { Row, Col, Card, Spinner, Alert, Form, Button, ButtonGroup, Table } from 'react-bootstrap'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell, BarChart, Bar } from 'recharts'
import { analyticsAPI } from '../services/api'
import DetailModal from '../components/DetailModal'

function RevenueAnalytics() {
  const [trends, setTrends] = useState(null)
  const [byService, setByService] = useState(null)
  const [byInsurance, setByInsurance] = useState(null)
  const [paymentStatus, setPaymentStatus] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [days, setDays] = useState(90)
  const [selectedService, setSelectedService] = useState(null)
  const [showServiceModal, setShowServiceModal] = useState(false)

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true)
        setError(null)
      const [trendsData, serviceData, insuranceData, paymentData] = await Promise.all([
        analyticsAPI.getRevenueTrends(days),
        analyticsAPI.getRevenueByService(),
        analyticsAPI.getRevenueByInsurance(),
        analyticsAPI.getPaymentStatus(),
      ])
      setTrends(trendsData)
      setByService(serviceData)
      setByInsurance(insuranceData)
        setPaymentStatus(paymentData)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [days])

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

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8']

  if (loading && !trends) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </div>
    )
  }

  if (!trends && !loading) return null

  // Removed topServices slicing - DataTable will handle display
  const insuranceChartData = byInsurance?.map(item => ({
    name: item.insurance_type,
    value: item.total_collected,
  })) || []

  const dayPresets = [30, 60, 90, 180, 365]

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h1 className="mb-0">Revenue Analytics</h1>
          <p className="text-muted mb-0">
            Analyze clinic revenue trends, service performance, insurance collections, and payment status. 
            Track daily revenue with moving averages and identify top revenue-generating services.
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
            <Col md={3}>
              <Form.Label><strong>Time Period:</strong> {days} days</Form.Label>
              <Form.Range
                min={7}
                max={365}
                step={1}
                value={days}
                onChange={(e) => setDays(Number(e.target.value))}
              />
            </Col>
            <Col md={9}>
              <Form.Label className="me-2"><strong>Quick Select:</strong></Form.Label>
              <ButtonGroup>
                {dayPresets.map(preset => (
                  <Button
                    key={preset}
                    variant={days === preset ? 'primary' : 'outline-primary'}
                    size="sm"
                    onClick={() => setDays(preset)}
                  >
                    {preset}d
                  </Button>
                ))}
              </ButtonGroup>
            </Col>
          </Row>
        </Card.Body>
      </Card>

      <Row className="g-4 mb-4">
        <Col lg={12}>
          <Card className="shadow-sm">
            <Card.Header className="d-flex justify-content-between align-items-center">
              <Card.Title as="h5" className="mb-0">
                Revenue Trends (Last {days} Days)
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(trends, `revenue_trends_${days}days.csv`)}
                disabled={!trends || trends.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip formatter={(value) => formatCurrency(value)} />
                  <Legend />
                  <Line type="monotone" dataKey="revenue" stroke="#0d6efd" name="Daily Revenue" />
                  <Line type="monotone" dataKey="seven_day_avg" stroke="#198754" name="7-Day Average" strokeDasharray="5 5" />
                  <Line type="monotone" dataKey="thirty_day_avg" stroke="#ffc107" name="30-Day Average" strokeDasharray="5 5" />
                </LineChart>
              </ResponsiveContainer>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-4 mb-4">
        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Revenue by Insurance Type
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={insuranceChartData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {insuranceChartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => formatCurrency(value)} />
                </PieChart>
              </ResponsiveContainer>
            </Card.Body>
          </Card>
        </Col>

        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Top Revenue Services (CPT Codes)
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart 
                  data={byService?.slice(0, 10) || []}
                  onClick={(data) => {
                    if (data && data.activePayload && data.activePayload[0]) {
                      const clickedCode = data.activePayload[0].payload.cpt_code
                      const service = byService?.find(s => s.cpt_code === clickedCode)
                      if (service) {
                        setSelectedService(service)
                        setShowServiceModal(true)
                      }
                    }
                  }}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="cpt_code" />
                  <YAxis />
                  <Tooltip formatter={(value) => formatCurrency(value)} />
                  <Legend />
                  <Bar 
                    dataKey="total_revenue" 
                    fill="#0d6efd" 
                    name="Revenue"
                    style={{ cursor: 'pointer' }}
                  />
                </BarChart>
              </ResponsiveContainer>
              <div className="mt-2 text-muted small">
                <p className="mb-0">Click on a bar to view detailed revenue information for that service.</p>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-4">
        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header className="d-flex justify-content-between align-items-center">
              <Card.Title as="h5" className="mb-0">
                Revenue by Service Type
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(byService, 'revenue_by_service.csv')}
                disabled={!byService || byService.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <Table striped bordered hover responsive size="sm">
                <thead>
                  <tr>
                    <th>CPT Code</th>
                    <th>Visits</th>
                    <th>Total Revenue</th>
                    <th>Avg Revenue</th>
                  </tr>
                </thead>
                <tbody>
                  {byService?.map((service, index) => (
                    <tr key={index}>
                      <td><strong>{service.cpt_code}</strong></td>
                      <td>{service.visit_count.toLocaleString()}</td>
                      <td>{formatCurrency(service.total_revenue)}</td>
                      <td>{formatCurrency(service.avg_revenue)}</td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </Card.Body>
          </Card>
        </Col>

        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header className="d-flex justify-content-between align-items-center">
              <Card.Title as="h5" className="mb-0">
                Payment Status Summary
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(paymentStatus, 'payment_status.csv')}
                disabled={!paymentStatus || paymentStatus.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <Table striped bordered hover responsive size="sm">
                <thead>
                  <tr>
                    <th>Status</th>
                    <th>Count</th>
                    <th>Total Billed</th>
                    <th>Collected</th>
                    <th>Outstanding</th>
                  </tr>
                </thead>
                <tbody>
                  {paymentStatus?.map((status, index) => (
                    <tr key={index}>
                      <td><strong>{status.payment_status}</strong></td>
                      <td>{status.count.toLocaleString()}</td>
                      <td>{formatCurrency(status.total_billed)}</td>
                      <td className="text-success">{formatCurrency(status.total_collected)}</td>
                      <td className="text-danger">{formatCurrency(status.total_outstanding)}</td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <DetailModal
        show={showServiceModal}
        onHide={() => setShowServiceModal(false)}
        title={`Service Details: ${selectedService?.cpt_code || ''}`}
        data={selectedService ? [selectedService] : []}
        columns={[
          {
            key: 'cpt_code',
            label: 'CPT Code',
            render: (value) => <strong>{value}</strong>
          },
          {
            key: 'visit_count',
            label: 'Visits',
            render: (value) => value ? value.toLocaleString() : 'N/A'
          },
          {
            key: 'total_revenue',
            label: 'Total Revenue',
            render: (value) => <strong>{formatCurrency(value || 0)}</strong>
          },
          {
            key: 'avg_revenue',
            label: 'Average Revenue',
            render: (value) => formatCurrency(value || 0)
          },
          {
            key: 'total_collected',
            label: 'Total Collected',
            render: (value) => <span className="text-success">{formatCurrency(value || 0)}</span>
          },
          {
            key: 'total_outstanding',
            label: 'Total Outstanding',
            render: (value) => <span className="text-danger">{formatCurrency(value || 0)}</span>
          },
        ]}
      />
    </>
  )
}

export default RevenueAnalytics

