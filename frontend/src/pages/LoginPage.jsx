import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Leaf, Lock, User } from 'lucide-react'
import { useAuth } from '../hooks/useAuth'
import { extractApiError } from '../services/api'
import { AlertBanner } from '../components/UI'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ username: '', password: '' })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const user = await login(form.username.trim(), form.password)
      navigate(user.role === 'admin' ? '/admin' : '/dashboard')
    } catch (err) {
      setError(extractApiError(err, 'Invalid username or password.'))
    } finally {
      setLoading(false)
    }
  }

  const fillDemo = (username, password) => {
    setForm({ username, password })
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-agri-50 via-white to-emerald-50 px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-agri-600 text-white shadow-lg shadow-agri-600/20">
            <Leaf className="h-7 w-7" />
          </div>
          <h1 className="font-display text-3xl font-extrabold text-slate-900">
            AgriSmart <span className="text-agri-600">AI</span>
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Smart Agriculture, AI Agronomy & Precision Farm Operations
          </p>
        </div>

        <div className="agri-card p-6 sm:p-8">
          <h2 className="text-xl font-bold text-slate-900 mb-1">Welcome back</h2>
          <p className="text-sm text-slate-500 mb-6">Sign in to access your farm intelligence workspace.</p>

          <AlertBanner type="error" message={error} onClose={() => setError('')} />

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600 mb-1.5">
                Username
              </label>
              <div className="relative">
                <User className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
                <input
                  type="text"
                  required
                  className="agri-input pl-10"
                  placeholder="Enter your username"
                  value={form.username}
                  onChange={(e) => setForm({ ...form, username: e.target.value })}
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600 mb-1.5">
                Password
              </label>
              <div className="relative">
                <Lock className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
                <input
                  type="password"
                  required
                  className="agri-input pl-10"
                  placeholder="Enter your password"
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                />
              </div>
            </div>

            <button type="submit" disabled={loading} className="agri-btn-primary w-full py-3">
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <div className="mt-6 rounded-xl bg-agri-50/70 border border-agri-100 p-3.5">
            <p className="text-xs font-semibold text-agri-900 mb-2">Local Seeded Demo Credentials:</p>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => fillDemo('farmer_ravi', 'Farmer@1234')}
                className="text-xs rounded-lg bg-white border border-agri-200 px-2.5 py-1.5 font-medium text-agri-800 hover:bg-agri-100"
              >
                Use Farmer Demo
              </button>
              <button
                type="button"
                onClick={() => fillDemo('admin_agri', 'Admin@1234')}
                className="text-xs rounded-lg bg-white border border-agri-200 px-2.5 py-1.5 font-medium text-agri-800 hover:bg-agri-100"
              >
                Use Admin Demo
              </button>
            </div>
          </div>

          <p className="mt-6 text-center text-sm text-slate-600">
            New to AgriSmart AI?{' '}
            <Link to="/register" className="font-semibold text-agri-600 hover:text-agri-700">
              Create farmer account
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
