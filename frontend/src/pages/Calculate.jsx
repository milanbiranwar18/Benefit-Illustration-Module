import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import { calculationService } from '../services/calculations'

export default function Calculate() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
    setError,
    watch,
  } = useForm({
    defaultValues: {
      dob: '',
      policy_start_date: new Date().toISOString().split('T')[0],
      sum_assured: 500000,
      policy_term: 20,
      premium_paying_term: 10,
      frequency: 'annual',
      policy_type: 'endowment',
    },
  })

  const onSubmit = async (values) => {
    setLoading(true)
    try {
      const { illustration } = await calculationService.calculate(values)
      toast.success('Illustration generated successfully!')
      navigate(`/illustrations/${illustration.id}`)
    } catch (err) {
      const errs = err.response?.data?.errors || {}
      Object.entries(errs).forEach(([field, msg]) => {
        setError(field === 'non_field_errors' ? 'root' : field, {
          message: Array.isArray(msg) ? msg[0] : msg,
        })
      })
      toast.error('Calculation failed. Check the validation errors.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <div className="container" style={{ maxWidth: 800 }}>
        <div className="card animate-fadeUp">
          <h2 className="mb-3">New Benefit Illustration</h2>
          <p className="text-secondary mb-3">Enter policy details below to generate a year-by-year projection.</p>

          <form onSubmit={handleSubmit(onSubmit)} noValidate>
            <div className="form-grid">
              <div className="form-group">
                <label>Policy Type</label>
                <select {...register('policy_type')}>
                  <option value="endowment">Endowment</option>
                  <option value="money_back">Money Back</option>
                  <option value="term">Term Plan</option>
                </select>
              </div>

              <div className="form-group">
                <label>Sum Assured (₹)</label>
                <input
                  type="number"
                  {...register('sum_assured', {
                    required: 'Required',
                    min: { value: 100000, message: 'Min ₹1,00,000' },
                  })}
                />
                {errors.sum_assured && <span className="field-error">{errors.sum_assured.message}</span>}
              </div>

              <div className="form-group">
                <label>Date of Birth</label>
                <input
                  type="date"
                  {...register('dob', { required: 'Required' })}
                />
                {errors.dob && <span className="field-error">{errors.dob.message}</span>}
              </div>

              <div className="form-group">
                <label>Policy Start Date</label>
                <input
                  type="date"
                  {...register('policy_start_date', { required: 'Required' })}
                />
                {errors.policy_start_date && <span className="field-error">{errors.policy_start_date.message}</span>}
              </div>

              <div className="form-group">
                <label>Policy Term (Years)</label>
                <input
                  type="number"
                  {...register('policy_term', {
                    required: 'Required',
                    min: { value: 10, message: 'Min 10 years' },
                    max: { value: 30, message: 'Max 30 years' },
                  })}
                />
                {errors.policy_term && <span className="field-error">{errors.policy_term.message}</span>}
              </div>

              <div className="form-group">
                <label>Premium Paying Term (Years)</label>
                <input
                  type="number"
                  {...register('premium_paying_term', {
                    required: 'Required',
                    min: { value: 5, message: 'Min 5 years' },
                    validate: (v) => parseInt(v) <= parseInt(watch('policy_term')) || 'Cannot exceed Policy Term',
                  })}
                />
                {errors.premium_paying_term && <span className="field-error">{errors.premium_paying_term.message}</span>}
              </div>

              <div className="form-group">
                <label>Premium Frequency</label>
                <select {...register('frequency')}>
                  <option value="annual">Annual</option>
                  <option value="semi_annual">Semi-Annual</option>
                  <option value="quarterly">Quarterly</option>
                  <option value="monthly">Monthly</option>
                </select>
              </div>
            </div>

            {errors.root && (
              <div className="mt-3" style={{ color: 'var(--danger)', fontSize: '0.9rem' }}>
                {errors.root.message}
              </div>
            )}

            <div className="mt-4 flex gap-2">
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => navigate('/dashboard')}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={loading}
              >
                {loading ? <><span className="spinner"/> Calculating…</> : 'Generate Illustration'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}
