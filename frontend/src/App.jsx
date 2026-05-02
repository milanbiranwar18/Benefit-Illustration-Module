import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import Navbar from './components/Navbar'
import ProtectedRoute from './components/ProtectedRoute'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Calculate from './pages/Calculate'
import IllustrationDetail from './pages/IllustrationDetail'
import { authService } from './services/auth'

export default function App() {
  const location = useLocation()
  const isAuthPage = ['/login', '/register'].includes(location.pathname)
  const isAuth = authService.isAuthenticated()

  return (
    <>
      {!isAuthPage && isAuth && <Navbar />}
      <Routes>
        <Route path="/" element={<Navigate to={isAuth ? "/dashboard" : "/login"} replace />} />
        
        <Route path="/login" element={isAuth ? <Navigate to="/dashboard" replace /> : <Login />} />
        <Route path="/register" element={isAuth ? <Navigate to="/dashboard" replace /> : <Register />} />
        
        <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/calculate" element={<ProtectedRoute><Calculate /></ProtectedRoute>} />
        <Route path="/illustrations/:id" element={<ProtectedRoute><IllustrationDetail /></ProtectedRoute>} />
        
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  )
}
