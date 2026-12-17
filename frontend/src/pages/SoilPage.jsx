import React, { useEffect, useState } from 'react'
import { FlaskConical, Plus, Trash2 } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, EmptyState, LoadingSpinner, Modal, PageHeader } from '../components/UI'

const EMPTY_SOIL = {
  farm: '',
  label: 'Soil Lab Sample',
  nitrogen: '',
  phosphorus: '',
  potassium: '',
  ph: '',
  temperature: '',
  humidity: '',
  rainfall: '',
  organic_carbon_pct: '',
  notes: '',
}

export default function SoilPage() {
  const [records, setRecords] = useState([])
  const [farms, setFarms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [form, setForm] = useState(EMPTY_SOIL)
  const [saving, setSaving] = useState(false)

  const loadData = async () => {
    try {
      const [sRes, fRes] = await Promise.all([api.get('/soil/'), api.get('/farms/')])
      setRecords(sRes.data.results || sRes.data)
      setFarms(fRes.data.results || fRes.data)
    } catch (err) {
      setError(extractApiError(err, 'Failed to load soil records.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await api.post('/soil/', {
        ...form,
        farm: form.farm ? Number(form.farm) : null,
        nitrogen: parseFloat(form.nitrogen),
        phosphorus: parseFloat(form.phosphorus),
        potassium: parseFloat(form.potassium),
        ph: parseFloat(form.ph),
        temperature: parseFloat(form.temperature),
        humidity: parseFloat(form.humidity),
        rainfall: parseFloat(form.rainfall),
        organic_carbon_pct: form.organic_carbon_pct ? parseFloat(form.organic_carbon_pct) : null,
      })
      setModalOpen(false)
      setForm(EMPTY_SOIL)
      await loadData()
    } catch (err) {
      setError(extractApiError(err, 'Failed to save soil record.'))
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this soil record?')) return
    try {
      await api.delete(`/soil/${id}/`)
      await loadData()
    } catch (err) {
      setError(extractApiError(err, 'Failed to delete record.'))
    }
  }

  const chartData = records.slice(0, 6).reverse().map((r) => ({
    label: r.label.slice(0, 14),
    N: r.nitrogen,
    P: r.phosphorus,
    K: r.potassium,
  }))

  return (
    <div>
      <PageHeader
        title="Soil Management & Analytics"
        subtitle="Track NPK macronutrients, soil pH, temperature, humidity, and rainfall with agronomic health scoring."
        action={
          <button onClick={() => setModalOpen(true)} className="agri-btn-primary">
            <Plus className="h-4 w-4" /> Record Soil Test
          </button>
        }
      />

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {loading ? (
        <LoadingSpinner label="Loading soil analytics..." />
      ) : records.length === 0 ? (
        <EmptyState
          icon={FlaskConical}
          title="No soil tests recorded"
          description="Enter NPK, pH, temperature, humidity, and rainfall values to evaluate soil health."
          action={
            <button onClick={() => setModalOpen(true)} className="agri-btn-primary">
              <Plus className="h-4 w-4" /> Add Soil Test
            </button>
          }
        />
      ) : (
        <>
          <div className="agri-card p-5 mb-6">
            <h2 className="text-base font-bold text-slate-900 mb-4">NPK Nutrient Comparison (kg/ha)</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="label" fontSize={12} />
                  <YAxis fontSize={12} />
                  <Tooltip />
                  <Bar dataKey="N" fill="#16a34a" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="P" fill="#0ea5e9" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="K" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {records.map((rec) => {
              const ind = rec.health_indicators || {}
              return (
                <div key={rec.id} className="agri-card p-5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="font-bold text-slate-900">{rec.label}</h3>
                      <p className="text-xs text-slate-500">
                        {rec.farm_name || 'Standalone Sample'} • {new Date(rec.recorded_at).toLocaleDateString()}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge tone={ind.health_score >= 75 ? 'green' : 'amber'}>
                        Score: {ind.health_score}/100 ({ind.overall_status})
                      </Badge>
                      <button onClick={() => handleDelete(rec.id)} className="text-rose-500 hover:text-rose-700 p-1">
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>

                  <div className="mt-4 grid grid-cols-4 gap-2 text-center text-xs">
                    <div className="rounded-xl bg-slate-50 p-2.5">
                      <p className="text-slate-500">N</p>
                      <p className="font-bold text-slate-900">{rec.nitrogen}</p>
                      <p className="text-[11px] text-agri-700">{ind.nitrogen_status}</p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-2.5">
                      <p className="text-slate-500">P</p>
                      <p className="font-bold text-slate-900">{rec.phosphorus}</p>
                      <p className="text-[11px] text-agri-700">{ind.phosphorus_status}</p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-2.5">
                      <p className="text-slate-500">K</p>
                      <p className="font-bold text-slate-900">{rec.potassium}</p>
                      <p className="text-[11px] text-agri-700">{ind.potassium_status}</p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-2.5">
                      <p className="text-slate-500">pH</p>
                      <p className="font-bold text-slate-900">{rec.ph}</p>
                      <p className="text-[11px] text-sky-700 truncate">{ind.ph_status}</p>
                    </div>
                  </div>

                  <div className="mt-3 flex flex-wrap gap-4 text-xs text-slate-500">
                    <span>Temp: <b>{rec.temperature}°C</b></span>
                    <span>Humidity: <b>{rec.humidity}%</b></span>
                    <span>Rainfall: <b>{rec.rainfall} mm</b></span>
                  </div>
                </div>
              )
            })}
          </div>
        </>
      )}

      <Modal open={modalOpen} title="Add Soil Health Record" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Sample Label *</label>
              <input
                type="text"
                required
                className="agri-input"
                value={form.label}
                onChange={(e) => setForm({ ...form, label: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Farm (Optional)</label>
              <select
                className="agri-input"
                value={form.farm}
                onChange={(e) => setForm({ ...form, farm: e.target.value })}
              >
                <option value="">Standalone Sample</option>
                {farms.map((f) => (
                  <option key={f.id} value={f.id}>{f.name}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-4 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">N (kg/ha) *</label>
              <input type="number" step="0.1" required className="agri-input" value={form.nitrogen} onChange={(e) => setForm({ ...form, nitrogen: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">P (kg/ha) *</label>
              <input type="number" step="0.1" required className="agri-input" value={form.phosphorus} onChange={(e) => setForm({ ...form, phosphorus: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">K (kg/ha) *</label>
              <input type="number" step="0.1" required className="agri-input" value={form.potassium} onChange={(e) => setForm({ ...form, potassium: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Soil pH *</label>
              <input type="number" step="0.1" min="0" max="14" required className="agri-input" value={form.ph} onChange={(e) => setForm({ ...form, ph: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Temp (°C) *</label>
              <input type="number" step="0.1" required className="agri-input" value={form.temperature} onChange={(e) => setForm({ ...form, temperature: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Humidity (%) *</label>
              <input type="number" step="0.1" min="0" max="100" required className="agri-input" value={form.humidity} onChange={(e) => setForm({ ...form, humidity: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Rainfall (mm) *</label>
              <input type="number" step="0.1" min="0" required className="agri-input" value={form.rainfall} onChange={(e) => setForm({ ...form, rainfall: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="agri-btn-secondary">Cancel</button>
            <button type="submit" disabled={saving} className="agri-btn-primary">
              {saving ? 'Saving...' : 'Save Soil Record'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
