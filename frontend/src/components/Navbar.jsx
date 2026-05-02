import { useNavigate, useLocation, Link } from 'react-router-dom'
import { authService } from '../services/auth'
import toast from 'react-hot-toast'

export default function Navbar() {
  const navigate = useNavigate()
  const { pathname } = useLocation()

  const handleLogout = async () => {
    await authService.logout()
    toast.success('Logged out successfully')
    navigate('/login')
  }

  return (
    <nav className="navbar">
      <div className="container navbar-inner">
          <Link to="/" className="navbar-brand">☂️ PolicyIllustrator</Link>
        <div className="navbar-nav">
          <Link
            to="/dashboard"
            className={`nav-link ${pathname === '/dashboard' ? 'active' : ''}`}
          >
            Dashboard
          </Link>
          <Link
            to="/calculate"
            className={`nav-link ${pathname === '/calculate' ? 'active' : ''}`}
          >
            New Illustration
          </Link>
          <button className="btn btn-outline btn-sm" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </nav>
  )
}
