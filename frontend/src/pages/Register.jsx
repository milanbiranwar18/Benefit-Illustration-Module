import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import { authService } from '../services/auth'

export default function Register() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
    setError,
  } = useForm()

  const onSubmit = async (values) => {
    setLoading(true)
    try {
      await authService.register({
        email: values.email,
        password: values.password,
        password2: values.password2,
        full_name: values.full_name,
        dob: values.dob,
        mobile: values.mobile,
      })
      toast.success('Account created! Welcome.')
      navigate('/dashboard')
    } catch (err) {
      const errs = err.response?.data?.errors || {}
      Object.entries(errs).forEach(([field, msg]) => {
        setError(field === 'non_field_errors' ? 'root' : field, {
          message: Array.isArray(msg) ? msg[0] : msg,
        })
      })
      toast.error('Registration failed. Please fix the errors below.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="card auth-card" style={{ maxWidth: 520 }}>
        <div className="auth-logo">
          <h1>☂️ PolicyIllustrator</h1>
          <p>Create your account</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} noValidate>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>

            <div className="form-group">
              <label htmlFor="reg-name">Full Name</label>
              <input
                id="reg-name"
                type="text"
                placeholder="Rahul Sharma"
                {...register('full_name', { required: 'Full name is required' })}
              />
              {errors.full_name && <span className="field-error">{errors.full_name.message}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="reg-email">Email Address</label>
              <input
                id="reg-email"
                type="email"
                placeholder="you@example.com"
                {...register('email', {
                  required: 'Email is required',
                  pattern: { value: /\S+@\S+\.\S+/, message: 'Invalid email format' },
                })}
              />
              {errors.email && <span className="field-error">{errors.email.message}</span>}
            </div>

            <div className="form-grid" style={{ gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div className="form-group">
                <label htmlFor="reg-dob">Date of Birth</label>
                <input
                  id="reg-dob"
                  type="date"
                  {...register('dob', { required: 'Date of birth is required' })}
                />
                {errors.dob && <span className="field-error">{errors.dob.message}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="reg-mobile">Mobile Number</label>
                <input
                  id="reg-mobile"
                  type="tel"
                  placeholder="9876543210"
                  maxLength={10}
                  {...register('mobile', {
                    required: 'Mobile is required',
                    pattern: { value: /^[6-9]\d{9}$/, message: 'Enter a valid 10-digit number' },
                  })}
                />
                {errors.mobile && <span className="field-error">{errors.mobile.message}</span>}
              </div>
            </div>

            <div className="form-grid" style={{ gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div className="form-group">
                <label htmlFor="reg-password">Password</label>
                <input
                  id="reg-password"
                  type="password"
                  placeholder="Min 8 characters"
                  {...register('password', { required: 'Password is required', minLength: { value: 8, message: 'Min 8 characters' } })}
                />
                {errors.password && <span className="field-error">{errors.password.message}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="reg-password2">Confirm Password</label>
                <input
                  id="reg-password2"
                  type="password"
                  placeholder="Repeat password"
                  {...register('password2', {
                    required: 'Please confirm your password',
                    validate: (v) => v === watch('password') || 'Passwords do not match',
                  })}
                />
                {errors.password2 && <span className="field-error">{errors.password2.message}</span>}
              </div>
            </div>

            {errors.root && (
              <div style={{
                background: 'rgba(239,68,68,0.1)',
                border: '1px solid rgba(239,68,68,0.3)',
                borderRadius: '8px',
                padding: '0.75rem 1rem',
                color: 'var(--danger)',
                fontSize: '0.88rem',
              }}>
                {errors.root.message}
              </div>
            )}

            <button
              id="register-submit"
              type="submit"
              className="btn btn-primary btn-full"
              disabled={loading}
            >
              {loading ? <><span className="spinner" /> Creating account…</> : 'Create Account'}
            </button>
          </div>
        </form>

        <div className="auth-footer">
          Already have an account? <Link to="/login">Sign in</Link>
        </div>
      </div>
    </div>
  )
}
