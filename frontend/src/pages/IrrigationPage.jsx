import React, { useEffect, useState } from 'react'
import { Activity, Cpu, Plus, Power, ShieldAlert, Trash2 } from 'lucide-react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, EmptyState, LoadingSpinner, Modal, PageHeader } from '../components/UI'

export default function IrrigationPage() {
  const [devices, setDevices] = useState([])
  const [farms, setFarms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [form, setForm] = useState({
    farm: '',
    device_code: '',
    name: '',
    hardware_type: 'ESP32',
    moisture_threshold_min: '32',
    moisture_threshold_max: '65',
  })

  const [authModal, setAuthModal] = useState(null) // { device, action, auto_mode? }
  const [authConfirmed, setAuthConfirmed] = useState(false)

  const loadData = async () => {
    try {
      const [dRes, fRes] = await Promise.all([api.get('/irrigation/'), api.get('/farms/')])
      setDevices(dRes.data.results || dRes.data)
      setFarms(fRes.data.results || fRes.data)
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleCreateDevice = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/irrigation/', {
        ...form,
        farm: Number(form.farm),
        moisture_threshold_min: parseFloat(form.moisture_threshold_min),
        moisture_threshold_max: parseFloat(form.moisture_threshold_max),
      })
      setModalOpen(false)
      setForm({
        farm: farms[0]?.id || '',
        device_code: '',
        name: '',
        hardware_type: 'ESP32',
        moisture_threshold_min: '32',
        moisture_threshold_max: '65',
      })
      await loadData()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const handleSimulate = async (device) => {
    setError('')
    try {
      const res = await api.post(`/irrigation/${device.id}/simulate-reading/`)
      if (res.data.rule_note) setNotice(res.data.rule_note)
      await loadData()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const handleAuthorizeSubmit = async () => {
    if (!authModal || !authConfirmed) return
    setError('')
    try {
      const res = await api.post(`/irrigation/${authModal.device.id}/control/`, {
        action: authModal.action,
        auto_mode: authModal.auto_mode,
        explicit_user_authorization: true,
      })
      setNotice(res.data.message)
      setAuthModal(null)
      setAuthConfirmed(false)
      await loadData()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Remove this IoT node?')) return
    try {
      await api.delete(`/irrigation/${id}/`)
      await loadData()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  return (
    <div>
      <PageHeader
        title="Smart Irrigation & IoT (ESP32 / Arduino)"
        subtitle="Simulated & MQTT-ready telemetry with strict explicit user authorization before physical valve activation."
        action={
          <button
            onClick={() => {
              setForm((prev) => ({ ...prev, farm: farms[0]?.id || '' }))
              setModalOpen(true)
            }}
            disabled={farms.length === 0}
            className="agri-btn-primary"
          >
            <Plus className="h-4 w-4" /> Register IoT Node
          </button>
        }
      />

      <AlertBanner type="success" message={notice} onClose={() => setNotice('')} />
      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {loading ? (
        <LoadingSpinner label="Loading IoT nodes..." />
      ) : devices.length === 0 ? (
        <EmptyState
          icon={Cpu}
          title="No IoT irrigation nodes registered"
          description="Register an ESP32, Arduino, or simulated node to monitor moisture, temperature, humidity, and valve controls."
        />
      ) : (
        <div className="space-y-6">
          {devices.map((dev) => {
            const latest = dev.latest_reading
            const chartSeries = [...(dev.recent_readings || [])].reverse().map((r) => ({
              time: new Date(r.recorded_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              moisture: r.soil_moisture_pct,
              temp: r.temperature_c,
            }))

            return (
              <div key={dev.id} className="agri-card p-6 space-y-5">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <h2 className="text-lg font-bold text-slate-900">{dev.name}</h2>
                      <Badge tone={dev.irrigation_active ? 'green' : 'slate'}>
                        Pump: {dev.irrigation_active ? 'ON' : 'OFF'}
                      </Badge>
                      <Badge tone={dev.auto_mode ? 'blue' : 'slate'}>
                        Auto Rules: {dev.auto_mode ? 'Authorized' : 'Off'}
                      </Badge>
                    </div>
                    <p className="text-xs text-slate-500 mt-1">
                      {dev.farm_name} • Hardware: {dev.hardware_type} • Code: <code>{dev.device_code}</code> • MQTT:{' '}
                      <code>{dev.mqtt_topic}</code>
                    </p>
                  </div>

                  <div className="flex flex-wrap gap-2">
                    <button onClick={() => handleSimulate(dev)} className="agri-btn-secondary text-xs py-2">
                      <Activity className="h-3.5 w-3.5" /> Simulate Sensor Packet
                    </button>
                    <button
                      onClick={() => {
                        setAuthConfirmed(false)
                        setAuthModal({
                          device: dev,
                          action: dev.irrigation_active ? 'OFF' : 'ON',
                        })
                      }}
                      className={dev.irrigation_active ? 'agri-btn-secondary text-xs py-2' : 'agri-btn-primary text-xs py-2'}
                    >
                      <Power className="h-3.5 w-3.5" />
                      {dev.irrigation_active ? 'Turn Pump OFF' : 'Authorize Pump ON'}
                    </button>
                    <button
                      onClick={() => {
                        setAuthConfirmed(false)
                        setAuthModal({
                          device: dev,
                          action: 'SET_AUTO',
                          auto_mode: !dev.auto_mode,
                        })
                      }}
                      className="agri-btn-secondary text-xs py-2"
                    >
                      {dev.auto_mode ? 'Disable Auto Rules' : 'Authorize Auto Rules'}
                    </button>
                    <button onClick={() => handleDelete(dev.id)} className="p-2 text-rose-500 hover:bg-rose-50 rounded-xl">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                {latest && (
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                    <div className="rounded-xl bg-sky-50 p-3">
                      <p className="text-slate-500">Soil Moisture</p>
                      <p className="text-xl font-extrabold text-sky-900">{latest.soil_moisture_pct}%</p>
                      <p className="text-[11px] text-slate-500">
                        Rule window: {dev.moisture_threshold_min}%–{dev.moisture_threshold_max}%
                      </p>
                    </div>
                    <div className="rounded-xl bg-amber-50 p-3">
                      <p className="text-slate-500">Temperature</p>
                      <p className="text-xl font-extrabold text-amber-900">{latest.temperature_c}°C</p>
                    </div>
                    <div className="rounded-xl bg-agri-50 p-3">
                      <p className="text-slate-500">Humidity</p>
                      <p className="text-xl font-extrabold text-agri-900">{latest.humidity_pct}%</p>
                    </div>
                    <div className="rounded-xl bg-slate-100 p-3">
                      <p className="text-slate-500">Telemetry Mode</p>
                      <p className="text-sm font-bold text-slate-800 mt-1">
                        {latest.is_simulated ? 'Simulated Node' : 'Hardware Ingest'}
                      </p>
                    </div>
                  </div>
                )}

                {chartSeries.length > 0 && (
                  <div className="h-52">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={chartSeries}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="time" fontSize={11} />
                        <YAxis fontSize={11} />
                        <Tooltip />
                        <Line type="monotone" dataKey="moisture" name="Soil Moisture %" stroke="#0284c7" strokeWidth={2.5} />
                        <Line type="monotone" dataKey="temp" name="Temp °C" stroke="#f59e0b" strokeWidth={2} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                )}

                {dev.recent_logs?.length > 0 && (
                  <div className="border-t border-slate-100 pt-3">
                    <p className="text-xs font-bold text-slate-600 mb-2">Authorization & Irrigation Audit Log</p>
                    <div className="space-y-1 text-xs text-slate-600">
                      {dev.recent_logs.slice(0, 4).map((l) => (
                        <div key={l.id} className="flex justify-between">
                          <span>
                            <b>{l.action}</b> ({l.trigger_source}) — {l.reason}
                          </span>
                          <span className="text-slate-400">{new Date(l.timestamp).toLocaleString()}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}

      {/* Register Device Modal */}
      <Modal open={modalOpen} title="Register IoT Irrigation Node" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleCreateDevice} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Farm *</label>
            <select required className="agri-input" value={form.farm} onChange={(e) => setForm({ ...form, farm: e.target.value })}>
              {farms.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Device Name *</label>
              <input type="text" required className="agri-input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Device Code *</label>
              <input type="text" required placeholder="ESP32-PLOT-02" className="agri-input" value={form.device_code} onChange={(e) => setForm({ ...form, device_code: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Hardware</label>
              <select className="agri-input" value={form.hardware_type} onChange={(e) => setForm({ ...form, hardware_type: e.target.value })}>
                <option value="ESP32">ESP32</option>
                <option value="Arduino">Arduino</option>
                <option value="Simulated">Simulated</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Min Moisture %</label>
              <input type="number" className="agri-input" value={form.moisture_threshold_min} onChange={(e) => setForm({ ...form, moisture_threshold_min: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Max Moisture %</label>
              <input type="number" className="agri-input" value={form.moisture_threshold_max} onChange={(e) => setForm({ ...form, moisture_threshold_max: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="agri-btn-secondary">Cancel</button>
            <button type="submit" className="agri-btn-primary">Register Node</button>
          </div>
        </form>
      </Modal>

      {/* Explicit Physical Authorization Modal */}
      <Modal
        open={Boolean(authModal)}
        title="Explicit Hardware Authorization Required"
        onClose={() => setAuthModal(null)}
      >
        <div className="space-y-4">
          <div className="flex items-start gap-3 rounded-xl bg-amber-50 border border-amber-200 p-4 text-sm text-amber-900">
            <ShieldAlert className="h-5 w-5 shrink-0 mt-0.5" />
            <p>
              Safety interlock: Physical irrigation valves/pumps will not be actuated without explicit user authorization.
              Action requested for <b>{authModal?.device?.name}</b>:{' '}
              <b>
                {authModal?.action === 'SET_AUTO'
                  ? authModal.auto_mode
                    ? 'Enable Automatic Threshold Rules'
                    : 'Disable Automatic Rules'
                  : `Turn Irrigation ${authModal?.action}`}
              </b>
            </p>
          </div>
          <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={authConfirmed}
              onChange={(e) => setAuthConfirmed(e.target.checked)}
              className="rounded text-agri-600"
            />
            I explicitly authorize this irrigation state change.
          </label>
          <div className="flex justify-end gap-2">
            <button onClick={() => setAuthModal(null)} className="agri-btn-secondary">Cancel</button>
            <button
              onClick={handleAuthorizeSubmit}
              disabled={!authConfirmed}
              className="agri-btn-primary"
            >
              Confirm & Authorize
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
