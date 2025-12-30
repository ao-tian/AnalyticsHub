import { useState, useMemo } from 'react'
import { Table, Form, InputGroup } from 'react-bootstrap'

/**
 * Reusable data table component with search and filtering
 * @param {Array} data - Array of objects to display
 * @param {Array} columns - Array of column definitions: { key, label, render }
 * @param {string} searchPlaceholder - Placeholder text for search input
 * @param {Function} exportToCSV - Function to export data to CSV
 * @param {string} exportFilename - Filename for CSV export
 * @param {Array} searchKeys - Optional array of column keys to search (if not provided, searches all columns)
 */
function DataTable({ data, columns, searchPlaceholder = 'Search...', exportToCSV, exportFilename, searchKeys = null }) {
  const [searchTerm, setSearchTerm] = useState('')
  const [sortColumn, setSortColumn] = useState(null)
  const [sortDirection, setSortDirection] = useState('asc')

  // Filter data based on search term
  const filteredData = useMemo(() => {
    if (!data || !searchTerm) return data || []
    
    const searchLower = searchTerm.toLowerCase()
    const keysToSearch = searchKeys || columns.map(col => col.key)
    
    return data.filter(row => {
      return keysToSearch.some(key => {
        const value = row[key]
        if (value === null || value === undefined) return false
        // For Patient ID, do exact or starts-with match
        if (key === 'patient_id') {
          const patientIdStr = String(value).toLowerCase()
          return patientIdStr === searchLower || patientIdStr.startsWith(searchLower)
        }
        return String(value).toLowerCase().includes(searchLower)
      })
    })
  }, [data, searchTerm, columns, searchKeys])

  // Sort data
  const sortedData = useMemo(() => {
    if (!sortColumn) return filteredData
    
    return [...filteredData].sort((a, b) => {
      let aVal = a[sortColumn]
      let bVal = b[sortColumn]
      
      // Handle null/undefined
      if (aVal === null || aVal === undefined) return 1
      if (bVal === null || bVal === undefined) return -1
      
      // Handle numbers
      if (typeof aVal === 'number' && typeof bVal === 'number') {
        return sortDirection === 'asc' ? aVal - bVal : bVal - aVal
      }
      
      // Handle strings
      aVal = String(aVal).toLowerCase()
      bVal = String(bVal).toLowerCase()
      if (sortDirection === 'asc') {
        return aVal < bVal ? -1 : aVal > bVal ? 1 : 0
      } else {
        return aVal > bVal ? -1 : aVal < bVal ? 1 : 0
      }
    })
  }, [filteredData, sortColumn, sortDirection])

  const handleSort = (columnKey) => {
    if (sortColumn === columnKey) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc')
    } else {
      setSortColumn(columnKey)
      setSortDirection('asc')
    }
  }

  const getSortIcon = (columnKey) => {
    if (sortColumn !== columnKey) return '↕'
    return sortDirection === 'asc' ? '↑' : '↓'
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <InputGroup style={{ maxWidth: '400px' }}>
          <InputGroup.Text>
            <svg width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
              <path d="M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001c.03.04.062.078.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1.007 1.007 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0z"/>
            </svg>
          </InputGroup.Text>
          <Form.Control
            type="text"
            placeholder={searchPlaceholder}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </InputGroup>
        <div className="text-muted small">
          Showing {sortedData.length} of {data?.length || 0} records
        </div>
      </div>

      <Table striped bordered hover responsive>
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                style={{ cursor: 'pointer', userSelect: 'none' }}
                onClick={() => col.sortable !== false && handleSort(col.key)}
                className={col.sortable !== false ? 'table-sortable' : ''}
              >
                {col.label}
                {col.sortable !== false && (
                  <span className="ms-2">{getSortIcon(col.key)}</span>
                )}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sortedData.length === 0 ? (
            <tr>
              <td colSpan={columns.length} className="text-center text-muted py-4">
                {searchTerm ? 'No results found' : 'No data available'}
              </td>
            </tr>
          ) : (
            sortedData.map((row, index) => (
              <tr key={index}>
                {columns.map((col) => (
                  <td key={col.key}>
                    {col.render ? col.render(row[col.key], row) : row[col.key]}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </Table>
    </div>
  )
}

export default DataTable

