import React, { useEffect, useState } from 'react'
import { Activity, MapPin, ShieldCheck, Sprout, Users } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader, StatCard } from '../components/UI'

export default function AdminPage() {
  const [analytics, setAnalytics] = useState(null)
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadAdmin = async () => {
    try {
      const [aRes, uRes] = await Promise.all([
        api.get('/analytics/admin-dashboard/'),
        api.get('/auth/admin/users/'),
      ])
      setAnalytics(aRes.data)
      setUsers(uRes.data.results || uRes.data)
    } catch (err) {
      setError(extractApiError(err, 'Admin access required.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAdmin()
  }, [])

  const toggleUserActive = async (u) => {
    try {
      await api.patch(`/auth/admin/users/${u.id}/`, { is_active: !u.is_active })
      await loadAdmin()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const toggleUserRole = async (u) => {
    const nextRole = u.role === 'admin' ? 'farmer' : 'admin'
    try {
      await api.patch(`/auth/admin/users/${u.id}/`, { role: nextRole })
      await loadAdmin()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  if (loading) return <LoadingSpinner label="Loading platform admin analytics..." />

  const sys = analytics?.system_totals || {}

  return (
    <div>
      <PageHeader
        title="Platform Admin Console"
        subtitle="Manage registered farmers, oversee farms & crops, monitor AI usage, and inspect disease detection activity."
      />

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <StatCard title="Registered Users" value={sys.total_users ?? 0} subtitle={`${sys.total_farmers ?? 0} farmers • ${sys.total_admins ?? 0} admins`} icon={Users} />
        <StatCard title="Total Farms" value={sys.total_farms ?? 0} icon={MapPin} />
        <StatCard title="Total Crops" value={sys.total_crops ?? 0} icon={Sprout} />
        <StatCard title="AI Operations" value={(analytics?.ai_usage?.crop_recommendations || 0) + (analytics?.ai_usage?.disease_detections || 0) + (analytics?.ai_usage?.assistant_messages || 0)} icon={Activity} accent="blue" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="agri-card p-5">
          <h2 className="text-base font-bold text-slate-900 mb-4">AI Module Usage Breakdown</h2>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics?.ai_usage_chart || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="module" fontSize={12} />
                <YAxis fontSize={12} />
                <Tooltip />
                <Bar dataKey="count" fill="#16a34a" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="agri-card p-5">
          <h2 className="text-base font-bold text-slate-900 mb-4">Recent Disease Detection Activity</h2>
          {analytics?.recent_disease_activity?.length ? (
            <div className="space-y-2.5 max-h-60 overflow-y-auto">
              {analytics.recent_disease_activity.map((d) => (
                <div key={d.id} className="rounded-xl border border-slate-100 bg-slate-50 p-3 flex justify-between items-center text-xs">
                  <div>
                    <p className="font-bold text-slate-900">{d.predicted_condition}</p>
                    <p className="text-slate-500">By {d.username} • {d.crop_label}</p>
                  </div>
                  <Badge tone={d.is_trained_model ? 'green' : 'amber'}>{d.model_status}</Badge>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500">No leaf scans recorded yet.</p>
          )}
        </div>
      </div>

      {/* User Management */}
      <div className="agri-card overflow-hidden mb-6">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center gap-2">
          <ShieldCheck className="h-5 w-5 text-agri-600" />
          <h2 className="font-bold text-slate-900">Registered Users Management</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="px-5 py-3">Username</th>
                <th className="px-5 py-3">Email</th>
                <th className="px-5 py-3">Location</th>
                <th className="px-5 py-3">Farms</th>
                <th className="px-5 py-3">Role</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="px-5 py-3 font-semibold text-slate-900">{u.username}</td>
                  <td className="px-5 py-3 text-slate-600">{u.email}</td>
                  <td className="px-5 py-3 text-slate-500">{u.location || '—'}</td>
                  <td className="px-5 py-3">{u.farms_count}</td>
                  <td className="px-5 py-3">
                    <Badge tone={u.role === 'admin' ? 'blue' : 'green'}>{u.role}</Badge>
                  </td>
                  <td className="px-5 py-3">
                    <Badge tone={u.is_active ? 'green' : 'rose'}>{u.is_active ? 'Active' : 'Disabled'}</Badge>
                  </td>
                  <td className="px-5 py-3 text-right space-x-2">
                    <button onClick={() => toggleUserRole(u)} className="text-xs font-semibold text-sky-700 hover:underline">
                      Switch Role
                    </button>
                    <button onClick={() => toggleUserActive(u)} className="text-xs font-semibold text-amber-700 hover:underline">
                      {u.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* All Farms Overview */}
      <div className="agri-card overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100">
          <h2 className="font-bold text-slate-900">All Farms Overview</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="px-5 py-3">Farm</th>
                <th className="px-5 py-3">Owner</th>
                <th className="px-5 py-3">Location</th>
                <th className="px-5 py-3">Area (Acres)</th>
                <th className="px-5 py-3">Soil Type</th>
                <th className="px-5 py-3">Crops</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(analytics?.farms_overview || []).map((f) => (
                <tr key={f.id}>
                  <td className="px-5 py-3 font-semibold text-slate-900">{f.name}</td>
                  <td className="px-5 py-3 text-slate-600">{f.owner}</td>
                  <td className="px-5 py-3 text-slate-500">{f.location}</td>
                  <td className="px-5 py-3">{f.area_acres}</td>
                  <td className="px-5 py-3">{f.soil_type}</td>
                  <td className="px-5 py-3">{f.crops_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
