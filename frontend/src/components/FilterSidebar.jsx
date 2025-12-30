import { useState, useEffect } from 'react'
import { Form, Button, Badge, Accordion, Offcanvas, ButtonGroup } from 'react-bootstrap'
import { useFilters } from '../context/FilterContext'

/**
 * Filter Sidebar Component
 * Shows filters in a collapsible sidebar with page-specific filter sections
 */
function FilterSidebar({ enabledSections = [] }) {
  const { updateFilters, setGeneratedSQL } = useFilters()
  const [show, setShow] = useState(false)
  const [filters, setFilters] = useState({
    // Date filters
    appointmentDateFrom: '',
    appointmentDateTo: '',
    
    // Patient filters
    patientGender: '',
    patientAgeMin: '',
    patientAgeMax: '',
    patientStatus: '',
    patientNeighborhood: '',
    
    // Doctor filters
    doctorId: '',
    
    // Appointment filters
    appointmentStatus: '',
    noShow: '',
    hasSMS: '',
    
    // Billing filters
    insuranceType: '',
    paymentStatus: '',
    minRevenue: '',
    maxRevenue: '',
  })

  const [activeFilters, setActiveFilters] = useState([])
  const [localGeneratedSQL, setLocalGeneratedSQL] = useState('')

  const updateFilter = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }))
  }

  const generateSQLWithFilters = (filterValues) => {
    const conditions = []
    const active = []

    // Date filters
    if (filterValues.appointmentDateFrom) {
      conditions.push(`a.appointment_day >= '${filterValues.appointmentDateFrom}'`)
      active.push(`Appointment Date >= ${filterValues.appointmentDateFrom}`)
    }
    if (filterValues.appointmentDateTo) {
      conditions.push(`a.appointment_day <= '${filterValues.appointmentDateTo}'`)
      active.push(`Appointment Date <= ${filterValues.appointmentDateTo}`)
    }

    // Patient filters
    if (filterValues.patientGender) {
      conditions.push(`p.gender = '${filterValues.patientGender}'`)
      active.push(`Gender = ${filterValues.patientGender}`)
    }
    if (filterValues.patientAgeMin) {
      conditions.push(`p.age_at_registration >= ${filterValues.patientAgeMin}`)
      active.push(`Age >= ${filterValues.patientAgeMin}`)
    }
    if (filterValues.patientAgeMax) {
      conditions.push(`p.age_at_registration <= ${filterValues.patientAgeMax}`)
      active.push(`Age <= ${filterValues.patientAgeMax}`)
    }
    if (filterValues.patientStatus) {
      conditions.push(`p.status::text = '${filterValues.patientStatus.toUpperCase()}'`)
      active.push(`Patient Status = ${filterValues.patientStatus}`)
    }
    if (filterValues.patientNeighborhood) {
      conditions.push(`a.neighbourhood = '${filterValues.patientNeighborhood}'`)
      active.push(`Neighborhood = ${filterValues.patientNeighborhood}`)
    }

    // Appointment filters
    if (filterValues.appointmentStatus) {
      conditions.push(`a.status::text = '${filterValues.appointmentStatus.toUpperCase()}'`)
      active.push(`Appointment Status = ${filterValues.appointmentStatus}`)
    }
    if (filterValues.noShow) {
      conditions.push(`a.no_show = '${filterValues.noShow}'`)
      active.push(`No-Show = ${filterValues.noShow}`)
    }
    if (filterValues.hasSMS !== '') {
      conditions.push(`a.sms_received = ${filterValues.hasSMS === 'true'}`)
      active.push(`SMS Received = ${filterValues.hasSMS === 'true' ? 'Yes' : 'No'}`)
    }

    // Doctor filters
    if (filterValues.doctorId) {
      conditions.push(`a.doctor_id = ${filterValues.doctorId}`)
      active.push(`Doctor ID = ${filterValues.doctorId}`)
    }

    // Billing filters
    if (filterValues.insuranceType) {
      conditions.push(`b.insurance_type::text = '${filterValues.insuranceType}'`)
      active.push(`Insurance = ${filterValues.insuranceType}`)
    }
    if (filterValues.paymentStatus) {
      conditions.push(`b.payment_status::text = '${filterValues.paymentStatus.toUpperCase()}'`)
      active.push(`Payment Status = ${filterValues.paymentStatus}`)
    }
    if (filterValues.minRevenue) {
      conditions.push(`b.billing_amount >= ${filterValues.minRevenue}`)
      active.push(`Revenue >= $${filterValues.minRevenue}`)
    }
    if (filterValues.maxRevenue) {
      conditions.push(`b.billing_amount <= ${filterValues.maxRevenue}`)
      active.push(`Revenue <= $${filterValues.maxRevenue}`)
    }

    setActiveFilters(active)

    // Build base query
    let whereClause = ''
    if (conditions.length > 0) {
      whereClause = 'WHERE ' + conditions.join(' AND ')
    }

    let sql = `-- Generated SQL Query\n`
    sql += `SELECT * FROM appointments a\n`
    sql += `JOIN patients p ON p.id = a.patient_id\n`
    sql += `LEFT JOIN billing b ON b.appointment_id = a.id\n`
    if (whereClause) {
      sql += whereClause + '\n'
    }
    sql += `LIMIT 100`

    setLocalGeneratedSQL(sql)
    
    // Update global filter context
    if (setGeneratedSQL) {
      setGeneratedSQL(sql)
    }
    if (updateFilters) {
      updateFilters(filterValues)
    }
  }

  const clearFilters = () => {
    const emptyFilters = {
      appointmentDateFrom: '',
      appointmentDateTo: '',
      patientGender: '',
      patientAgeMin: '',
      patientAgeMax: '',
      patientStatus: '',
      patientNeighborhood: '',
      doctorId: '',
      appointmentStatus: '',
      noShow: '',
      hasSMS: '',
      insuranceType: '',
      paymentStatus: '',
      minRevenue: '',
      maxRevenue: '',
    }
    setFilters(emptyFilters)
    setActiveFilters([])
    setLocalGeneratedSQL('')
    if (updateFilters) updateFilters(emptyFilters)
    if (setGeneratedSQL) setGeneratedSQL('')
  }

  // Generate SQL when filters change
  useEffect(() => {
    generateSQLWithFilters(filters)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters])

  // Determine which sections to show based on enabledSections prop
  const showDates = !enabledSections.length || enabledSections.includes('dates')
  const showPatients = !enabledSections.length || enabledSections.includes('patients')
  const showAppointments = !enabledSections.length || enabledSections.includes('appointments')
  const showDoctors = !enabledSections.length || enabledSections.includes('doctors')
  const showBilling = !enabledSections.length || enabledSections.includes('billing')

  return (
    <>
      <div className="d-flex justify-content-end mb-3">
        <ButtonGroup>
          <Button
            variant={activeFilters.length > 0 ? "primary" : "outline-primary"}
            onClick={() => setShow(true)}
            className="d-flex align-items-center"
          >
            <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" className="me-2">
              <path d="M6 10.5a.5.5 0 0 1 .5-.5h3a.5.5 0 0 1 0 1h-3a.5.5 0 0 1-.5-.5zm-2-3a.5.5 0 0 1 .5-.5h7a.5.5 0 0 1 0 1h-7a.5.5 0 0 1-.5-.5zm-2-3a.5.5 0 0 1 .5-.5h11a.5.5 0 0 1 0 1h-11a.5.5 0 0 1-.5-.5z"/>
            </svg>
            Filters
            {activeFilters.length > 0 && (
              <Badge bg={activeFilters.length > 0 ? "light" : "primary"} text={activeFilters.length > 0 ? "dark" : "white"} className="ms-2">
                {activeFilters.length}
              </Badge>
            )}
          </Button>
          {activeFilters.length > 0 && (
            <Button variant="outline-secondary" onClick={clearFilters} title="Clear all filters">
              Clear
            </Button>
          )}
        </ButtonGroup>
      </div>

      <Offcanvas show={show} onHide={() => setShow(false)} placement="end" style={{ width: '400px' }}>
        <Offcanvas.Header closeButton>
          <Offcanvas.Title>Data Filters</Offcanvas.Title>
        </Offcanvas.Header>
        <Offcanvas.Body>
          {activeFilters.length > 0 && (
            <div className="mb-3 p-2 bg-light rounded">
              <strong className="d-block mb-2">Active Filters:</strong>
              <div>
                {activeFilters.map((filter, index) => (
                  <Badge key={index} bg="primary" className="me-1 mb-1">
                    {filter}
                  </Badge>
                ))}
              </div>
            </div>
          )}

          <Accordion defaultActiveKey={showDates ? "dates" : null} alwaysOpen>
            {showDates && (
              <Accordion.Item eventKey="dates">
                <Accordion.Header>Date Filters</Accordion.Header>
                <Accordion.Body>
                  <Form.Group className="mb-3">
                    <Form.Label>Appointment Date From</Form.Label>
                    <Form.Control
                      type="date"
                      value={filters.appointmentDateFrom}
                      onChange={(e) => updateFilter('appointmentDateFrom', e.target.value)}
                    />
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>Appointment Date To</Form.Label>
                    <Form.Control
                      type="date"
                      value={filters.appointmentDateTo}
                      onChange={(e) => updateFilter('appointmentDateTo', e.target.value)}
                    />
                  </Form.Group>
                </Accordion.Body>
              </Accordion.Item>
            )}

            {showPatients && (
              <Accordion.Item eventKey="patient">
                <Accordion.Header>Patient Filters</Accordion.Header>
                <Accordion.Body>
                  <Form.Group className="mb-3">
                    <Form.Label>Gender</Form.Label>
                    <Form.Select
                      value={filters.patientGender}
                      onChange={(e) => updateFilter('patientGender', e.target.value)}
                    >
                      <option value="">All</option>
                      <option value="M">Male</option>
                      <option value="F">Female</option>
                    </Form.Select>
                  </Form.Group>
                  <div className="row">
                    <div className="col">
                      <Form.Group className="mb-3">
                        <Form.Label>Age Min</Form.Label>
                        <Form.Control
                          type="number"
                          min="0"
                          max="120"
                          value={filters.patientAgeMin}
                          onChange={(e) => updateFilter('patientAgeMin', e.target.value)}
                        />
                      </Form.Group>
                    </div>
                    <div className="col">
                      <Form.Group className="mb-3">
                        <Form.Label>Age Max</Form.Label>
                        <Form.Control
                          type="number"
                          min="0"
                          max="120"
                          value={filters.patientAgeMax}
                          onChange={(e) => updateFilter('patientAgeMax', e.target.value)}
                        />
                      </Form.Group>
                    </div>
                  </div>
                  {enabledSections.includes('patients') && (
                    <>
                      <Form.Group className="mb-3">
                        <Form.Label>Patient Status</Form.Label>
                        <Form.Select
                          value={filters.patientStatus}
                          onChange={(e) => updateFilter('patientStatus', e.target.value)}
                        >
                          <option value="">All</option>
                          <option value="ACTIVE">Active</option>
                          <option value="INACTIVE">Inactive</option>
                        </Form.Select>
                      </Form.Group>
                      <Form.Group className="mb-3">
                        <Form.Label>Neighborhood</Form.Label>
                        <Form.Control
                          type="text"
                          value={filters.patientNeighborhood}
                          onChange={(e) => updateFilter('patientNeighborhood', e.target.value)}
                          placeholder="Enter neighborhood"
                        />
                      </Form.Group>
                    </>
                  )}
                </Accordion.Body>
              </Accordion.Item>
            )}

            {showAppointments && (
              <Accordion.Item eventKey="appointment">
                <Accordion.Header>Appointment Filters</Accordion.Header>
                <Accordion.Body>
                  <Form.Group className="mb-3">
                    <Form.Label>Appointment Status</Form.Label>
                    <Form.Select
                      value={filters.appointmentStatus}
                      onChange={(e) => updateFilter('appointmentStatus', e.target.value)}
                    >
                      <option value="">All</option>
                      <option value="completed">Completed</option>
                      <option value="no_show">No-Show</option>
                      <option value="cancelled">Cancelled</option>
                    </Form.Select>
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>No-Show</Form.Label>
                    <Form.Select
                      value={filters.noShow}
                      onChange={(e) => updateFilter('noShow', e.target.value)}
                    >
                      <option value="">All</option>
                      <option value="Yes">Yes</option>
                      <option value="No">No</option>
                    </Form.Select>
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>SMS Received</Form.Label>
                    <Form.Select
                      value={filters.hasSMS}
                      onChange={(e) => updateFilter('hasSMS', e.target.value)}
                    >
                      <option value="">All</option>
                      <option value="true">Yes</option>
                      <option value="false">No</option>
                    </Form.Select>
                  </Form.Group>
                </Accordion.Body>
              </Accordion.Item>
            )}

            {showDoctors && (
              <Accordion.Item eventKey="doctor">
                <Accordion.Header>Doctor Filters</Accordion.Header>
                <Accordion.Body>
                  <Form.Group className="mb-3">
                    <Form.Label>Doctor ID</Form.Label>
                    <Form.Control
                      type="number"
                      value={filters.doctorId}
                      onChange={(e) => updateFilter('doctorId', e.target.value)}
                      placeholder="Enter doctor ID"
                    />
                  </Form.Group>
                </Accordion.Body>
              </Accordion.Item>
            )}

            {showBilling && (
              <Accordion.Item eventKey="billing">
                <Accordion.Header>Billing & Revenue Filters</Accordion.Header>
                <Accordion.Body>
                  <Form.Group className="mb-3">
                    <Form.Label>Insurance Type</Form.Label>
                    <Form.Select
                      value={filters.insuranceType}
                      onChange={(e) => updateFilter('insuranceType', e.target.value)}
                    >
                      <option value="">All</option>
                      <option value="Private">Private</option>
                      <option value="Medicare">Medicare</option>
                      <option value="Medicaid">Medicaid</option>
                      <option value="Government">Government</option>
                      <option value="Uninsured">Uninsured</option>
                    </Form.Select>
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>Payment Status</Form.Label>
                    <Form.Select
                      value={filters.paymentStatus}
                      onChange={(e) => updateFilter('paymentStatus', e.target.value)}
                    >
                      <option value="">All</option>
                      <option value="paid">Paid</option>
                      <option value="pending">Pending</option>
                      <option value="denied">Denied</option>
                      <option value="partial">Partial</option>
                    </Form.Select>
                  </Form.Group>
                  <div className="row">
                    <div className="col">
                      <Form.Group className="mb-3">
                        <Form.Label>Min Revenue ($)</Form.Label>
                        <Form.Control
                          type="number"
                          min="0"
                          value={filters.minRevenue}
                          onChange={(e) => updateFilter('minRevenue', e.target.value)}
                        />
                      </Form.Group>
                    </div>
                    <div className="col">
                      <Form.Group className="mb-3">
                        <Form.Label>Max Revenue ($)</Form.Label>
                        <Form.Control
                          type="number"
                          min="0"
                          value={filters.maxRevenue}
                          onChange={(e) => updateFilter('maxRevenue', e.target.value)}
                        />
                      </Form.Group>
                    </div>
                  </div>
                </Accordion.Body>
              </Accordion.Item>
            )}
          </Accordion>

          {localGeneratedSQL && (
            <div className="mt-4">
              <Form.Label><strong>Generated SQL Query:</strong></Form.Label>
              <Form.Control
                as="textarea"
                rows={6}
                value={localGeneratedSQL}
                readOnly
                style={{ fontFamily: 'monospace', fontSize: '0.8rem', backgroundColor: '#f8f9fa' }}
              />
            </div>
          )}
        </Offcanvas.Body>
      </Offcanvas>
    </>
  )
}

export default FilterSidebar
