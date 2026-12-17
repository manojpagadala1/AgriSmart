import React, { useEffect, useState } from 'react'
import { Edit2, MapPin, Plus, Search, Trash2 } from 'lucide-react'
import api, { extractApiError } from '../services/api'
import {
  AlertBanner,
  Badge,
  EmptyState,
  LoadingSpinner,
  Modal,
  PageHeader,
} from '../components/UI'

const SOIL_TYPES = ['Alluvial', 'Black', 'Red', 'Laterite', 'Sandy', 'Clay', 'Loamy', 'Silty']

const EMPTY_FORM = {
  name: '',
  location: '',
  area_acres: '',
  soil_type: 'Loamy',
  irrigation_method: 'Drip Irrigation',
  latitude: '',
  longitude: '',
  notes: '',
}

export default function FarmsPage() {
  const [farms, setFarms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [soilFilter, setSoilFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)

  const loadFarms = async () => {
    try {
      const res = await api.get('/farms/', {
        params: { search: search || undefined, soil_type: soilFilter || undefined },
      })
      setFarms(res.data.results || res.data)
    } catch (err) {
      setError(extractApiError(err, 'Failed to load farms.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadFarms()
  }, [search, soilFilter])

  const openCreate = () => {
    setEditing(null)
    setForm(EMPTY_FORM)
    setModalOpen(true)
  }

  const openEdit = (farm) => {
    setEditing(farm)
    setForm({
      name: farm.name,
      location: farm.location,
      area_acres: farm.area_acres,
      soil_type: farm.soil_type,
      irrigation_method: farm.irrigation_method || '',
      latitude: farm.latitude ?? '',
      longitude: farm.longitude ?? '',
      notes: farm.notes || '',
    })
    setModalOpen(true)
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    const payload = {
      ...form,
      area_acres: parseFloat(form.area_acres),
      latitude: form.latitude === '' ? null : parseFloat(form.latitude),
      longitude: form.longitude === '' ? null : parseFloat(form.longitude),
    }
    try {
      if (editing) {
        await api.patch(`/farms/${editing.id}/`, payload)
      } else {
        await api.post('/farms/', payload)
      }
      setModalOpen(false)
      await loadFarms()
    } catch (err) {
      setError(extractApiError(err, 'Failed to save farm.'))
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (farm) => {
    if (!window.confirm(`Delete farm "${farm.name}" and its linked records?`)) return
    try {
      await api.delete(`/farms/${farm.id}/`)
      await loadFarms()
    } catch (err) {
      setError(extractApiError(err, 'Failed to delete farm.'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Farm Management"
        subtitle="Register land parcels, track soil types, acreage, and geographic coordinates."
        action={
          <button onClick={openCreate} className="agri-btn-primary">
            <Plus className="h-4 w-4" /> Add Farm
          </button>
        }
      />

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      <div className="agri-card p-4 mb-6 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            className="agri-input pl-10"
            placeholder="Search by farm name or location..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select
          className="agri-input sm:w-52"
          value={soilFilter}
          onChange={(e) => setSoilFilter(e.target.value)}
        >
          <option value="">All Soil Types</option>
          {SOIL_TYPES.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading farms..." />
      ) : farms.length === 0 ? (
        <EmptyState
          icon={MapPin}
          title="No farms found"
          description="Add your first agricultural plot to start tracking crops, soil health, and irrigation."
          action={
            <button onClick={openCreate} className="agri-btn-primary">
              <Plus className="h-4 w-4" /> Add Farm
            </button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {farms.map((farm) => (
            <div key={farm.id} className="agri-card p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h3 className="text-lg font-bold text-slate-900">{farm.name}</h3>
                    <p className="text-sm text-slate-500 flex items-center gap-1 mt-0.5">
                      <MapPin className="h-3.5 w-3.5 text-agri-600" /> {farm.location}
                    </p>
                  </div>
                  <Badge tone="green">{farm.soil_type}</Badge>
                </div>

                <div className="mt-4 grid grid-cols-2 gap-3 rounded-xl bg-slate-50 p-3 text-xs">
                  <div>
                    <p className="text-slate-500">Land Area</p>
                    <p className="font-bold text-slate-900 text-sm">{farm.area_acres} acres</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Active Crops</p>
                    <p className="font-bold text-slate-900 text-sm">{farm.crops_count}</p>
                  </div>
                </div>

                <p className="mt-3 text-xs text-slate-500">
                  <span className="font-semibold text-slate-700">Irrigation:</span>{' '}
                  {farm.irrigation_method || 'Not specified'}
                </p>
                {farm.notes && <p className="mt-2 text-xs text-slate-500 line-clamp-2">{farm.notes}</p>}
              </div>

              <div className="mt-5 pt-3 border-t border-slate-100 flex items-center justify-end gap-2">
                <button onClick={() => openEdit(farm)} className="agri-btn-secondary py-1.5 px-3 text-xs">
                  <Edit2 className="h-3.5 w-3.5" /> Edit
                </button>
                <button
                  onClick={() => handleDelete(farm)}
                  className="inline-flex items-center gap-1 rounded-xl border border-rose-200 px-3 py-1.5 text-xs font-semibold text-rose-600 hover:bg-rose-50"
                >
                  <Trash2 className="h-3.5 w-3.5" /> Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal open={modalOpen} title={editing ? 'Update Farm' : 'Add New Farm'} onClose={() => setModalOpen(false)}>
        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Farm Name *</label>
            <input
              type="text"
              required
              className="agri-input"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Location *</label>
              <input
                type="text"
                required
                className="agri-input"
                placeholder="District, State"
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Area (Acres) *</label>
              <input
                type="number"
                step="0.01"
                min="0.01"
                required
                className="agri-input"
                value={form.area_acres}
                onChange={(e) => setForm({ ...form, area_acres: e.target.value })}
              />
            </div>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Soil Type</label>
              <select
                className="agri-input"
                value={form.soil_type}
                onChange={(e) => setForm({ ...form, soil_type: e.target.value })}
              >
                {SOIL_TYPES.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Irrigation Method</label>
              <input
                type="text"
                className="agri-input"
                value={form.irrigation_method}
                onChange={(e) => setForm({ ...form, irrigation_method: e.target.value })}
              />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Latitude (Optional)</label>
              <input
                type="number"
                step="any"
                className="agri-input"
                value={form.latitude}
                onChange={(e) => setForm({ ...form, latitude: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Longitude (Optional)</label>
              <input
                type="number"
                step="any"
                className="agri-input"
                value={form.longitude}
                onChange={(e) => setForm({ ...form, longitude: e.target.value })}
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Notes</label>
            <textarea
              rows={2}
              className="agri-input"
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="agri-btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="agri-btn-primary">
              {saving ? 'Saving...' : editing ? 'Save Changes' : 'Create Farm'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
