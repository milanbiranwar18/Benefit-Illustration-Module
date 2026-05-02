import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { calculationService } from '../services/calculations'
import IllustrationTable from '../components/IllustrationTable'

const fmt = (v) =>
  v == null ? '—' : '₹' + Number(v).toLocaleString('en-IN', { maximumFractionDigits: 0 })

export default function IllustrationDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    calculationService.getIllustration(id)
      .then((res) => setData(res.illustration))
      .catch(() => navigate('/dashboard'))
      .finally(() => setLoading(false))
  }, [id, navigate])

  if (loading) return <div className="page text-center" style={{ paddingTop: '5rem' }}><span className="spinner"/></div>
  if (!data) return null

  return (
    <div className="page">
      <div className="container">
        <button className="btn btn-outline btn-sm mb-3" onClick={() => navigate('/dashboard')}>
          ← Back to Dashboard
        </button>

        <div className="card mb-4 animate-fadeUp">
          <div className="flex justify-between items-center mb-3">
            <h2>Illustration Details</h2>
            <span className={`badge badge-${data.status === 'completed' ? 'success' : 'warning'}`}>
              {data.status}
            </span>
          </div>

          <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(150px, 1fr))', marginBottom: 0 }}>
            <div><div className="stat-label">Plan</div><div className="font-medium" style={{ textTransform: 'capitalize' }}>{data.policy_type}</div></div>
            <div><div className="stat-label">Sum Assured</div><div className="font-medium">{fmt(data.sum_assured)}</div></div>
            <div><div className="stat-label">Term</div><div className="font-medium">{data.policy_term} Yrs</div></div>
            <div><div className="stat-label">PPT</div><div className="font-medium">{data.premium_paying_term} Yrs</div></div>
            <div><div className="stat-label">Entry Age</div><div className="font-medium">{data.entry_age}</div></div>
            <div><div className="stat-label">Base Premium</div><div className="font-medium text-accent">{fmt(data.annual_premium)}</div></div>
          </div>
        </div>

        <h3 className="mb-2">Projection Table</h3>
        {data.results && data.results.length > 0 ? (
          <IllustrationTable rows={data.results} />
        ) : (
          <div className="card text-center text-muted">No projection data available.</div>
        )}
      </div>
    </div>
  )
}
