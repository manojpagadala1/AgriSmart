import React, { useEffect, useState } from 'react'
import { Calendar, Edit2, History, Plus, Search, Sprout, Trash2 } from 'lucide-react'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, EmptyState, LoadingSpinner, Modal, PageHeader } from '../components/UI'

const STAGES = ['planned', 'germination', 'vegetative', 'flowering', 'fruiting', 'ripening', 'harvested']
const SEASONS = ['Kharif', 'Rabi', 'Zaid', 'Perennial']

const EMPTY_CROP = {
  farm: '',
  name: '',
  variety: '',
  season: 'Kharif',
  growth_stage: 'germination',
  area_allocated_acres: '1.0',
  planting_date: '',
  expected_harvest_date: '',
  actual_harvest_date: '',
  estimated_yield_kg: '',
  notes: '',
}

export default function CropsPage() {
  const [crops, setCrops] = useState([])
  const [farms, setFarms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [stageFilter, setStageFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY_CROP)
  const [saving, setSaving] = useState(false)

  const [historyCrop, setHistoryCrop] = useState(null)
  const [activityForm, setActivityForm] = useState({ activity_type: '', description: '', activity_date: '' })

  const loadData = async () => {
    try {
      const [cRes, fRes] = await Promise.all([
        api.get('/crops/', { params: { search: search || undefined, growth_stage: stageFilter || undefined } }),
        api.get('/farms/'),
      ])
      setCrops(cRes.data.results || cRes.data)
      setFarms(fRes.data.results || fRes.data)
    } catch (err) {
      setError(extractApiError(err, 'Failed to load crops.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [search, stageFilter])

  const openCreate = () => {
    setEditing(null)
    setForm({ ...EMPTY_CROP, farm: farms[0]?.id || '', planting_date: new Date().toISOString().slice(0, 10) })
    setModalOpen(true)
  }

  const openEdit = (crop) => {
    setEditing(crop)
    setForm({
      farm: crop.farm,
      name: crop.name,
      variety: crop.variety || '',
      season: crop.season,
      growth_stage: crop.growth_stage,
      area_allocated_acres: crop.area_allocated_acres,
      planting_date: crop.planting_date,
      expected_harvest_date: crop.expected_harvest_date || '',
      actual_harvest_date: crop.actual_harvest_date || '',
      estimated_yield_kg: crop.estimated_yield_kg || '',
      notes: crop.notes || '',
    })
    setModalOpen(true)
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    const payload = {
      ...form,
      farm: Number(form.farm),
      expected_harvest_date: form.expected_harvest_date || null,
      actual_harvest_date: form.actual_harvest_date || null,
      estimated_yield_kg: form.estimated_yield_kg || null,
    }
    try {
      if (editing) await api.patch(`/crops/${editing.id}/`, payload)
      else await api.post('/crops/', payload)
      setModalOpen(false)
      await loadData()
    } catch (err) {
      setError(extractApiError(err, 'Failed to save crop.'))
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (crop) => {
    if (!window.confirm(`Delete crop "${crop.name}"?`)) return
    try {
      await api.delete(`/crops/${crop.id}/`)
      await loadData()
    } catch (err) {
      setError(extractApiError(err, 'Failed to delete crop.'))
    }
  }

  const handleAddActivity = async (e) => {
    e.preventDefault()
    if (!historyCrop) return
    try {
      await api.post(`/crops/${historyCrop.id}/activities/`, activityForm)
      setActivityForm({ activity_type: '', description: '', activity_date: new Date().toISOString().slice(0, 10) })
      await loadData()
      const updated = await api.get(`/crops/${historyCrop.id}/`)
      setHistoryCrop(updated.data)
    } catch (err) {
      setError(extractApiError(err, 'Failed to log crop activity.'))
    }
  }

  return (
    <div>
      <PageHeader
        title="Crop Management & History"
        subtitle="Track crop varieties, growth stages, planting/harvest schedules, and field operations."
        action={
          <button onClick={openCreate} disabled={farms.length === 0} className="agri-btn-primary">
            <Plus className="h-4 w-4" /> Add Crop
          </button>
        }
      />

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {farms.length === 0 && !loading && (
        <AlertBanner
          type="info"
          message="Create at least one farm in Farm Management before adding crops."
        />
      )}

      <div className="agri-card p-4 mb-6 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            className="agri-input pl-10"
            placeholder="Search crop name, variety, or farm..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select
          className="agri-input sm:w-52"
          value={stageFilter}
          onChange={(e) => setStageFilter(e.target.value)}
        >
          <option value="">All Growth Stages</option>
          {STAGES.map((s) => (
            <option key={s} value={s} className="capitalize">{s}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading crops..." />
      ) : crops.length === 0 ? (
        <EmptyState
          icon={Sprout}
          title="No crop records yet"
          description="Add a crop cycle to monitor growth stages, expected harvest dates, and activity logs."
          action={
            farms.length > 0 && (
              <button onClick={openCreate} className="agri-btn-primary">
                <Plus className="h-4 w-4" /> Add Crop
              </button>
            )
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {crops.map((crop) => (
            <div key={crop.id} className="agri-card p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-lg font-bold text-slate-900">
                      {crop.name} {crop.variety && <span className="text-sm font-normal text-slate-500">({crop.variety})</span>}
                    </h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {crop.farm_name} • {crop.season} • {crop.area_allocated_acres} acres
                    </p>
                  </div>
                  <Badge tone={crop.growth_stage === 'harvested' ? 'blue' : 'green'}>
                    {crop.growth_stage}
                  </Badge>
                </div>

                <div className="mt-4 grid grid-cols-2 gap-3 rounded-xl bg-slate-50 p-3 text-xs">
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-agri-600" />
                    <div>
                      <p className="text-slate-500">Planted</p>
                      <p className="font-semibold text-slate-900">{crop.planting_date}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-amber-600" />
                    <div>
                      <p className="text-slate-500">Expected Harvest</p>
                      <p className="font-semibold text-slate-900">{crop.expected_harvest_date || '—'}</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap justify-between items-center gap-2">
                <button
                  onClick={() => {
                    setHistoryCrop(crop)
                    setActivityForm({
                      activity_type: '',
                      description: '',
                      activity_date: new Date().toISOString().slice(0, 10),
                    })
                  }}
                  className="agri-btn-secondary py-1.5 px-3 text-xs"
                >
                  <History className="h-3.5 w-3.5" /> History ({crop.activities?.length || 0})
                </button>
                <div className="flex gap-2">
                  <button onClick={() => openEdit(crop)} className="agri-btn-secondary py-1.5 px-3 text-xs">
                    <Edit2 className="h-3.5 w-3.5" /> Edit
                  </button>
                  <button
                    onClick={() => handleDelete(crop)}
                    className="inline-flex items-center gap-1 rounded-xl border border-rose-200 px-3 py-1.5 text-xs font-semibold text-rose-600 hover:bg-rose-50"
                  >
                    <Trash2 className="h-3.5 w-3.5" /> Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create/Edit Modal */}
      <Modal open={modalOpen} title={editing ? 'Update Crop' : 'Add Crop'} onClose={() => setModalOpen(false)}>
        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Farm *</label>
            <select
              required
              className="agri-input"
              value={form.farm}
              onChange={(e) => setForm({ ...form, farm: e.target.value })}
            >
              {farms.map((f) => (
                <option key={f.id} value={f.id}>{f.name} ({f.location})</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Crop Name *</label>
              <input
                type="text"
                required
                className="agri-input"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Variety</label>
              <input
                type="text"
                className="agri-input"
                value={form.variety}
                onChange={(e) => setForm({ ...form, variety: e.target.value })}
              />
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Season</label>
              <select className="agri-input" value={form.season} onChange={(e) => setForm({ ...form, season: e.target.value })}>
                {SEASONS.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Growth Stage</label>
              <select className="agri-input" value={form.growth_stage} onChange={(e) => setForm({ ...form, growth_stage: e.target.value })}>
                {STAGES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Acres</label>
              <input
                type="number"
                step="0.01"
                required
                className="agri-input"
                value={form.area_allocated_acres}
                onChange={(e) => setForm({ ...form, area_allocated_acres: e.target.value })}
              />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Planting Date *</label>
              <input
                type="date"
                required
                className="agri-input"
                value={form.planting_date}
                onChange={(e) => setForm({ ...form, planting_date: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Expected Harvest</label>
              <input
                type="date"
                className="agri-input"
                value={form.expected_harvest_date}
                onChange={(e) => setForm({ ...form, expected_harvest_date: e.target.value })}
              />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="agri-btn-secondary">Cancel</button>
            <button type="submit" disabled={saving} className="agri-btn-primary">
              {saving ? 'Saving...' : editing ? 'Update Crop' : 'Add Crop'}
            </button>
          </div>
        </form>
      </Modal>

      {/* Crop History Modal */}
      <Modal
        open={Boolean(historyCrop)}
        title={`Crop History: ${historyCrop?.name || ''}`}
        onClose={() => setHistoryCrop(null)}
      >
        <form onSubmit={handleAddActivity} className="space-y-3 mb-6 rounded-xl bg-slate-50 p-4 border border-slate-100">
          <p className="text-xs font-bold uppercase text-slate-600">Log Field Activity</p>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="text"
              required
              placeholder="Activity (e.g. Irrigation, Weeding)"
              className="agri-input"
              value={activityForm.activity_type}
              onChange={(e) => setActivityForm({ ...activityForm, activity_type: e.target.value })}
            />
            <input
              type="date"
              required
              className="agri-input"
              value={activityForm.activity_date}
              onChange={(e) => setActivityForm({ ...activityForm, activity_date: e.target.value })}
            />
          </div>
          <input
            type="text"
            required
            placeholder="Operation notes..."
            className="agri-input"
            value={activityForm.description}
            onChange={(e) => setActivityForm({ ...activityForm, description: e.target.value })}
          />
          <button type="submit" className="agri-btn-primary text-xs py-2">Log Activity</button>
        </form>

        <div className="space-y-3">
          {historyCrop?.activities?.length ? (
            historyCrop.activities.map((a) => (
              <div key={a.id} className="rounded-xl border border-slate-100 p-3 text-sm">
                <div className="flex justify-between font-semibold text-slate-900">
                  <span>{a.activity_type}</span>
                  <span className="text-xs text-slate-400">{a.activity_date}</span>
                </div>
                <p className="text-xs text-slate-600 mt-1">{a.description}</p>
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500">No activities recorded for this crop yet.</p>
          )}
        </div>
      </Modal>
    </div>
  )
}
