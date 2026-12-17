import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Activity,
  CloudSun,
  FlaskConical,
  MapPin,
  Sparkles,
  Sprout,
  TrendingUp,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader, StatCard } from '../components/UI'

const STAGE_COLORS = ['#16a34a', '#22c55e', '#4ade80', '#eab308', '#f97316', '#0ea5e9', '#64748b']

export default function DashboardPage() {
  const [data, setData] = useState(null)
  const [weather, setWeather] = useState(null)
  const [weatherErr, setWeatherErr] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        const res = await api.get('/analytics/farmer-dashboard/')
        setData(res.data)
        try {
          const wRes = await api.get('/weather/current/', {
            params: { location: res.data.default_location || 'Hyderabad' },
          })
          setWeather(wRes.data)
        } catch (wErr) {
          setWeatherErr(extractApiError(wErr, 'Live weather unavailable'))
        }
      } catch (err) {
        setError(extractApiError(err, 'Failed to load dashboard overview.'))
      } finally {
        setLoading(false)
      }
    }
    loadDashboard()
  }, [])

  if (loading) return <LoadingSpinner label="Loading farmer intelligence dashboard..." />

  const totals = data?.totals || {}
  const soil = data?.soil_health || {}
  const indicators = soil?.indicators

  return (
    <div>
      <PageHeader
        title="Farmer Dashboard"
        subtitle="Real-time overview of your farms, crop cycles, soil analytics, weather, and finances."
        action={
          <div className="flex gap-2">
            <Link to="/recommendations" className="agri-btn-primary">
              <Sparkles className="h-4 w-4" /> AI Crop Advisor
            </Link>
            <Link to="/assistant" className="agri-btn-secondary">
              Ask AI Assistant
            </Link>
          </div>
        }
      />

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {/* Top KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <StatCard
          title="Total Farms"
          value={totals.total_farms ?? 0}
          subtitle={`${totals.total_area_acres ?? 0} total acres registered`}
          icon={MapPin}
          accent="green"
        />
        <StatCard
          title="Active Crops"
          value={totals.active_crops ?? 0}
          subtitle={`${totals.total_crops ?? 0} total crop records`}
          icon={Sprout}
          accent="green"
        />
        <StatCard
          title="Soil Health Score"
          value={indicators ? `${indicators.health_score}/100` : 'No Test'}
          subtitle={indicators ? `${indicators.overall_status} • pH ${soil.latest_record?.ph}` : 'Add a soil record'}
          icon={FlaskConical}
          accent={indicators?.health_score >= 75 ? 'green' : 'amber'}
        />
        <StatCard
          title="Net Profit / Loss"
          value={`₹${Number(totals.net_profit_loss || 0).toLocaleString()}`}
          subtitle={`Revenue ₹${Number(totals.total_income || 0).toLocaleString()} • Exp ₹${Number(totals.total_expenses || 0).toLocaleString()}`}
          icon={TrendingUp}
          accent={(totals.net_profit_loss || 0) >= 0 ? 'green' : 'rose'}
        />
      </div>

      {/* Middle Row: Weather + Soil Health + AI Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        {/* Live Weather Card */}
        <div className="agri-card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <CloudSun className="h-5 w-5 text-agri-600" /> Live Field Weather
            </h2>
            <Link to="/weather" className="text-xs font-semibold text-agri-600 hover:underline">
              7-Day Forecast
            </Link>
          </div>
          {weather ? (
            <div>
              <p className="text-xs font-medium text-slate-500">{weather.location.resolved_name}</p>
              <div className="mt-3 flex items-baseline gap-3">
                <span className="text-4xl font-extrabold text-slate-900">
                  {weather.current.temperature_c}°C
                </span>
                <Badge tone="green">{weather.current.condition}</Badge>
              </div>
              <div className="mt-4 grid grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3 text-xs">
                <div>
                  <p className="text-slate-500">Humidity</p>
                  <p className="font-bold text-slate-900">{weather.current.humidity_pct}%</p>
                </div>
                <div>
                  <p className="text-slate-500">Rainfall</p>
                  <p className="font-bold text-slate-900">{weather.current.rainfall_mm} mm</p>
                </div>
                <div>
                  <p className="text-slate-500">Wind</p>
                  <p className="font-bold text-slate-900">{weather.current.wind_speed_kmh} km/h</p>
                </div>
              </div>
              <p className="mt-3 text-[11px] text-slate-400">Source: {weather.source}</p>
            </div>
          ) : (
            <p className="text-sm text-slate-500">{weatherErr || 'No weather data available.'}</p>
          )}
        </div>

        {/* Soil Health Overview */}
        <div className="agri-card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <FlaskConical className="h-5 w-5 text-agri-600" /> Soil Health Overview
            </h2>
            <Link to="/soil" className="text-xs font-semibold text-agri-600 hover:underline">
              Manage Soil
            </Link>
          </div>
          {soil?.latest_record ? (
            <div className="space-y-3">
              <p className="text-xs text-slate-500">{soil.latest_record.label}</p>
              <div className="grid grid-cols-2 gap-2.5 text-sm">
                <div className="rounded-xl border border-slate-100 bg-slate-50 p-2.5">
                  <span className="text-xs text-slate-500">Nitrogen (N)</span>
                  <div className="flex items-center justify-between mt-1">
                    <span className="font-bold">{soil.latest_record.nitrogen}</span>
                    <Badge tone={indicators.nitrogen_status === 'Optimal' ? 'green' : 'amber'}>
                      {indicators.nitrogen_status}
                    </Badge>
                  </div>
                </div>
                <div className="rounded-xl border border-slate-100 bg-slate-50 p-2.5">
                  <span className="text-xs text-slate-500">Phosphorus (P)</span>
                  <div className="flex items-center justify-between mt-1">
                    <span className="font-bold">{soil.latest_record.phosphorus}</span>
                    <Badge tone={indicators.phosphorus_status === 'Optimal' ? 'green' : 'amber'}>
                      {indicators.phosphorus_status}
                    </Badge>
                  </div>
                </div>
                <div className="rounded-xl border border-slate-100 bg-slate-50 p-2.5">
                  <span className="text-xs text-slate-500">Potassium (K)</span>
                  <div className="flex items-center justify-between mt-1">
                    <span className="font-bold">{soil.latest_record.potassium}</span>
                    <Badge tone={indicators.potassium_status === 'Optimal' ? 'green' : 'amber'}>
                      {indicators.potassium_status}
                    </Badge>
                  </div>
                </div>
                <div className="rounded-xl border border-slate-100 bg-slate-50 p-2.5">
                  <span className="text-xs text-slate-500">Soil pH</span>
                  <div className="flex items-center justify-between mt-1">
                    <span className="font-bold">{soil.latest_record.ph}</span>
                    <Badge tone="blue">{indicators.ph_status.split(' ')[0]}</Badge>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-500">No soil test recorded yet. Add NPK readings in Soil Health.</p>
          )}
        </div>

        {/* AI Recommendations */}
        <div className="agri-card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-agri-600" /> Recent AI Recommendations
            </h2>
            <Link to="/recommendations" className="text-xs font-semibold text-agri-600 hover:underline">
              Run New
            </Link>
          </div>
          {data?.ai_recommendations?.length ? (
            <div className="space-y-2.5">
              {data.ai_recommendations.map((rec) => (
                <div
                  key={rec.id}
                  className="flex items-center justify-between rounded-xl border border-slate-100 bg-agri-50/40 px-3.5 py-2.5"
                >
                  <div>
                    <p className="text-sm font-bold text-slate-900">{rec.top_crop}</p>
                    <p className="text-xs text-slate-500">{rec.season || 'General Season'}</p>
                  </div>
                  <Badge tone="green">{rec.confidence_pct}% match</Badge>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-sm text-slate-500">
              No ML crop recommendations run yet.{' '}
              <Link to="/recommendations" className="text-agri-600 font-semibold hover:underline">
                Run ML advisor
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Charts Row: Income vs Expense & Crop Growth Status */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        <div className="agri-card p-5 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Monthly Expense & Income Analytics</h2>
            <Link to="/finance" className="text-xs font-semibold text-agri-600 hover:underline">
              View Ledger
            </Link>
          </div>
          {data?.finance_chart?.length ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.finance_chart}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="month" fontSize={12} />
                  <YAxis fontSize={12} />
                  <Tooltip />
                  <Bar dataKey="income" name="Income (₹)" fill="#16a34a" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="expenses" name="Expenses (₹)" fill="#f97316" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="py-12 text-center text-sm text-slate-500">Add financial records to view monthly charts.</p>
          )}
        </div>

        <div className="agri-card p-5">
          <h2 className="text-base font-bold text-slate-900 mb-4">Crop Growth Status</h2>
          {data?.crop_growth_status?.length ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.crop_growth_status}
                    dataKey="count"
                    nameKey="growth_stage"
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    label={({ growth_stage, count }) => `${growth_stage} (${count})`}
                  >
                    {data.crop_growth_status.map((_, idx) => (
                      <Cell key={idx} fill={STAGE_COLORS[idx % STAGE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="py-12 text-center text-sm text-slate-500">No crops planted yet.</p>
          )}
        </div>
      </div>

      {/* Recent Farming Activities */}
      <div className="agri-card p-5">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Activity className="h-5 w-5 text-agri-600" /> Recent Farming Activities
          </h2>
          <Link to="/crops" className="text-xs font-semibold text-agri-600 hover:underline">
            All Crops
          </Link>
        </div>
        {data?.recent_activities?.length ? (
          <div className="divide-y divide-slate-100">
            {data.recent_activities.map((act) => (
              <div key={act.id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-slate-900">
                    {act.activity_type} — <span className="text-agri-700">{act.crop_name}</span>
                  </p>
                  <p className="text-xs text-slate-500">
                    {act.farm_name}: {act.description}
                  </p>
                </div>
                <span className="text-xs font-medium text-slate-400 shrink-0">{act.activity_date}</span>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-slate-500">No farming activities logged yet.</p>
        )}
      </div>
    </div>
  )
}
