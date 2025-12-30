import { Modal, Button, Table, Spinner } from 'react-bootstrap'

/**
 * Reusable modal component for displaying detail data
 * @param {boolean} show - Whether the modal is visible
 * @param {Function} onHide - Function to close the modal
 * @param {string} title - Modal title
 * @param {Array} data - Array of objects to display
 * @param {Array} columns - Array of column definitions: { key, label, render }
 * @param {boolean} loading - Loading state
 */
function DetailModal({ show, onHide, title, data, columns, loading = false }) {
  return (
    <Modal show={show} onHide={onHide} size="lg" centered>
      <Modal.Header closeButton>
        <Modal.Title>{title}</Modal.Title>
      </Modal.Header>
      <Modal.Body>
        {loading ? (
          <div className="text-center py-5">
            <Spinner animation="border" role="status">
              <span className="visually-hidden">Loading...</span>
            </Spinner>
          </div>
        ) : data && data.length > 0 ? (
          <Table striped bordered hover responsive size="sm">
            <thead>
              <tr>
                {columns.map((col) => (
                  <th key={col.key}>{col.label}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.map((row, index) => (
                <tr key={index}>
                  {columns.map((col) => (
                    <td key={col.key}>
                      {col.render ? col.render(row[col.key], row) : row[col.key]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </Table>
        ) : (
          <div className="text-center text-muted py-4">
            No data available
          </div>
        )}
      </Modal.Body>
      <Modal.Footer>
        <Button variant="secondary" onClick={onHide}>
          Close
        </Button>
      </Modal.Footer>
    </Modal>
  )
}

export default DetailModal

