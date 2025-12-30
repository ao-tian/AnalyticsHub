import { Navbar, Nav, Container } from 'react-bootstrap'
import { Link, useLocation } from 'react-router-dom'

function Layout({ children }) {
  const location = useLocation()

      const navLinks = [
        { path: '/dashboard', label: 'Dashboard' },
        { path: '/no-shows', label: 'No-Shows' },
        { path: '/revenue', label: 'Revenue' },
        { path: '/patients', label: 'Patients' },
        { path: '/doctors', label: 'Doctors' },
        { path: '/diagnoses', label: 'Diagnoses' },
      ]

      const isActive = (path) => {
        if (path === '/patients') {
          return location.pathname.startsWith('/patients')
        }
        return location.pathname === path
      }

  return (
    <>
      <Navbar bg="primary" variant="dark" expand="lg" className="shadow-sm">
        <Container fluid>
          <Navbar.Brand className="brand-title">
            AnalyticsHub
          </Navbar.Brand>
          <Navbar.Toggle aria-controls="basic-navbar-nav" />
          <Navbar.Collapse id="basic-navbar-nav">
            <Nav className="ms-auto">
              {navLinks.map((link) => (
                <Nav.Link
                  key={link.path}
                  as={Link}
                  to={link.path}
                  className={isActive(link.path) ? 'active nav-link-active' : 'nav-link-custom'}
                >
                  {link.label}
                </Nav.Link>
              ))}
            </Nav>
          </Navbar.Collapse>
        </Container>
      </Navbar>
      {children}
    </>
  )
}

export default Layout

