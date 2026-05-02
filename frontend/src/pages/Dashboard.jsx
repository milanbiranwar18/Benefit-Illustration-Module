import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { calculationService } from '../services/calculations'
import { authService } from '../services/auth'

const statusBadge = (s) => {
  const map = { completed: 'badge-success', pending: 'badge-warning', failed: 'badge-danger' }
  return <span className={`badge ${map[s] || 'badge-info'}`}>{s}</span>
}

const fmt = (v) =>
  v == null ? '—' : '₹' + Number(v).toLocaleString('en-IN', { maximumFractionDigits: 0 })

export default function Dashboard() {
  const navigate = useNavigate()
  const [illustrations, setIllustrations] = useState([])
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const [profileData, listData] = await Promise.all([
          authService.getProfile(),
          calculationService.listIllustrations(),
        ])
        setProfile(profileData)
        setIllustrations(listData.illustrations || [])
      } catch {
        // handled by axios interceptor
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const completed = illustrations.filter((i) => i.status === 'completed').length
  const failed = illustrations.filter((i) => i.status === 'failed').length

  return (
    <div className="page">
      <div className="container">
        {/* Hero */}
        <div className="hero-gradient animate-fadeUp">
          <h1 style={{ marginBottom: '0.5rem' }}>
            Welcome back{profile && (profile.name || profile.masked_name) ? `, ${profile.name || profile.masked_name}` : ''} 👋
          </h1>
          <p className="text-secondary">{profile?.email}</p>
        </div>

        {/* Stats */}
        <div className="stats-grid animate-fadeUp">
          <div className="stat-card">
            <div className="stat-label">Total Illustrations</div>
            <div className="stat-value">{loading ? '…' : illustrations.length}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Completed</div>
            <div className="stat-value" style={{ color: 'var(--success)' }}>
              {loading ? '…' : completed}
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Failed</div>
            <div className="stat-value" style={{ color: 'var(--danger)' }}>
              {loading ? '…' : failed}
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Latest SA</div>
            <div className="stat-value" style={{ fontSize: '1.3rem' }}>
              {loading ? '…' : illustrations[0] ? fmt(illustrations[0].sum_assured) : '—'}
            </div>
          </div>
        </div>

        {/* Illustrations list */}
        <div className="flex justify-between items-center mb-2">
          <h2>Recent Illustrations</h2>
          <button
            id="new-illustration-btn"
            className="btn btn-primary btn-sm"
            onClick={() => navigate('/calculate')}
          >
            + New Illustration
          </button>
        </div>

        {loading ? (
          <div className="text-center text-muted mt-4" style={{ padding: '3rem' }}>
            <div className="spinner" style={{ width: 32, height: 32, margin: '0 auto 1rem' }} />
            <p>Loading illustrations…</p>
          </div>
        ) : illustrations.length === 0 ? (
          <div className="card text-center" style={{ padding: '3rem' }}>
            <p style={{ fontSize: '3rem', marginBottom: '1rem' }}>📊</p>
            <h3 className="mb-1">No illustrations yet</h3>
            <p className="text-muted mb-3">Generate your first benefit illustration to get started.</p>
            <button className="btn btn-primary" onClick={() => navigate('/calculate')}>
              Create Illustration
            </button>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {illustrations.map((ill) => (
              <div
                key={ill.id}
                id={`illustration-row-${ill.id}`}
                className="illustration-row"
                onClick={() => navigate(`/illustrations/${ill.id}`)}
              >
                <div>
                  <div className="flex items-center gap-1 mb-1">
                    <span className="font-medium" style={{ textTransform: 'capitalize' }}>
                      {ill.policy_type}
                    </span>
                    {statusBadge(ill.status)}
                  </div>
                  <div className="text-sm text-secondary">
                    SA: {fmt(ill.sum_assured)} &nbsp;·&nbsp;
                    Term: {ill.policy_term}y &nbsp;·&nbsp;
                    PPT: {ill.premium_paying_term}y &nbsp;·&nbsp;
                    Age: {ill.entry_age}
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-accent font-bold">{fmt(ill.annual_premium)} / yr</div>
                  <div className="text-xs text-muted mt-1">
                    {new Date(ill.created_at).toLocaleDateString('en-IN')}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
