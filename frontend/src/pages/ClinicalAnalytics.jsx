import { useState, useEffect } from 'react'
import { Row, Col, Card, Spinner, Alert, Form, Button, Table } from 'react-bootstrap'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts'
import { analyticsAPI } from '../services/api'
import DetailModal from '../components/DetailModal'

function ClinicalAnalytics() {
  const [topDiagnoses, setTopDiagnoses] = useState(null)
  const [trends, setTrends] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [limit, setLimit] = useState(20)
  const [selectedDiagnosis, setSelectedDiagnosis] = useState(null)
  const [showDiagnosisModal, setShowDiagnosisModal] = useState(false)

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true)
        setError(null)
        const [topData, trendsData] = await Promise.all([
          analyticsAPI.getTopDiagnoses(limit),
          analyticsAPI.getDiagnosisTrends(),
        ])
        setTopDiagnoses(topData)
        setTrends(trendsData)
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

  if (loading && !topDiagnoses) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </div>
    )
  }

  if (!topDiagnoses && !loading) return null

  const chartData = topDiagnoses?.slice(0, 10).map(d => ({
    code: d.diagnosis_code,
    count: d.diagnosis_count,
  })) || []

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h1 className="mb-0">Clinical Analytics</h1>
          <p className="text-muted mb-0">
            Track diagnosis patterns and trends. View the most common diagnoses (ICD-10 codes), 
            patient counts per diagnosis, and how diagnoses trend over time.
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
              <Form.Label><strong>Top N Diagnoses:</strong></Form.Label>
              <Form.Range
                min={5}
                max={100}
                step={5}
                value={limit}
                onChange={(e) => setLimit(Number(e.target.value))}
              />
              <div className="text-center mt-2">
                <Form.Control
                  type="number"
                  min={5}
                  max={100}
                  value={limit}
                  onChange={(e) => {
                    const val = Number(e.target.value)
                    if (val >= 5 && val <= 100) setLimit(val)
                  }}
                  style={{ width: '80px', display: 'inline-block' }}
                />
                <span className="ms-2">diagnoses</span>
              </div>
            </Col>
            <Col md={8}>
              <Form.Label className="me-2"><strong>Quick Select:</strong></Form.Label>
              <Button variant={limit === 10 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(10)}>Top 10</Button>
              <Button variant={limit === 20 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(20)}>Top 20</Button>
              <Button variant={limit === 50 ? 'primary' : 'outline-primary'} size="sm" className="me-2" onClick={() => setLimit(50)}>Top 50</Button>
              <Button variant={limit === 100 ? 'primary' : 'outline-primary'} size="sm" onClick={() => setLimit(100)}>Top 100</Button>
            </Col>
          </Row>
        </Card.Body>
      </Card>

      <Row className="g-4 mb-4">
        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Top Diagnoses by Frequency
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart 
                  data={chartData} 
                  layout="vertical"
                  onClick={(data) => {
                    if (data && data.activePayload && data.activePayload[0]) {
                      const clickedCode = data.activePayload[0].payload.code
                      const diagnosis = topDiagnoses?.find(d => d.diagnosis_code === clickedCode)
                      if (diagnosis) {
                        setSelectedDiagnosis(diagnosis)
                        setShowDiagnosisModal(true)
                      }
                    }
                  }}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" />
                  <YAxis dataKey="code" type="category" width={80} />
                  <Tooltip />
                  <Legend />
                  <Bar 
                    dataKey="count" 
                    fill="#0d6efd" 
                    name="Diagnosis Count"
                    style={{ cursor: 'pointer' }}
                  />
                </BarChart>
              </ResponsiveContainer>
              <div className="mt-2 text-muted small">
                <p className="mb-0">Click on a bar to view detailed information about that diagnosis.</p>
              </div>
            </Card.Body>
          </Card>
        </Col>

        <Col lg={6}>
          <Card className="shadow-sm">
            <Card.Header>
              <Card.Title as="h5" className="mb-0">
                Diagnosis Trends Over Time
              </Card.Title>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="diagnosis_count" stroke="#0d6efd" name="Diagnoses" />
                  <Line type="monotone" dataKey="unique_patients" stroke="#198754" name="Unique Patients" />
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
                Top {limit} Diagnoses Details
              </Card.Title>
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => exportToCSV(topDiagnoses, `top_diagnoses_${limit}.csv`)}
                disabled={!topDiagnoses || topDiagnoses.length === 0}
              >
                Export CSV
              </Button>
            </Card.Header>
            <Card.Body>
              <Table striped bordered hover responsive>
                <thead>
                  <tr>
                    <th>Diagnosis Code</th>
                    <th>Description</th>
                    <th>Count</th>
                    <th>Unique Patients</th>
                    <th>First Diagnosis</th>
                    <th>Last Diagnosis</th>
                  </tr>
                </thead>
                <tbody>
                  {topDiagnoses?.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="text-center text-muted py-4">
                        No data available
                      </td>
                    </tr>
                  ) : (
                    topDiagnoses?.map((diagnosis, index) => (
                      <tr key={index}>
                        <td><strong>{diagnosis.diagnosis_code}</strong></td>
                        <td>{diagnosis.diagnosis_description || 'N/A'}</td>
                        <td>{diagnosis.diagnosis_count.toLocaleString()}</td>
                        <td>{diagnosis.unique_patients.toLocaleString()}</td>
                        <td>{diagnosis.first_diagnosis_date}</td>
                        <td>{diagnosis.last_diagnosis_date}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </Table>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <DetailModal
        show={showDiagnosisModal}
        onHide={() => setShowDiagnosisModal(false)}
        title={`Diagnosis Details: ${selectedDiagnosis?.diagnosis_code || ''}`}
        data={selectedDiagnosis ? [selectedDiagnosis] : []}
        columns={[
          {
            key: 'diagnosis_code',
            label: 'Diagnosis Code',
            render: (value) => <strong>{value}</strong>
          },
          {
            key: 'diagnosis_description',
            label: 'Description',
            render: (value) => value || 'N/A'
          },
          {
            key: 'diagnosis_count',
            label: 'Count',
            render: (value) => value.toLocaleString()
          },
          {
            key: 'unique_patients',
            label: 'Unique Patients',
            render: (value) => value.toLocaleString()
          },
          { key: 'first_diagnosis_date', label: 'First Diagnosis' },
          { key: 'last_diagnosis_date', label: 'Last Diagnosis' },
        ]}
      />
    </>
  )
}

export default ClinicalAnalytics

