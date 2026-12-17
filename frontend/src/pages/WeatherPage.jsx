import React, { useEffect, useState } from 'react'
import { CloudRain, CloudSun, Droplets, Search, Wind } from 'lucide-react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader } from '../components/UI'

export default function WeatherPage() {
  const [location, setLocation] = useState('')
  const [weather, setWeather] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchWeather = async (locQuery) => {
    setLoading(true)
    setError('')
    try {
      const res = await api.get('/weather/current/', {
        params: locQuery ? { location: locQuery } : {},
      })
      setWeather(res.data)
    } catch (err) {
      setError(extractApiError(err, 'Unable to fetch weather data.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchWeather('')
  }, [])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (location.trim()) fetchWeather(location.trim())
  }

  return (
    <div>
      <PageHeader
        title="Live Weather & 7-Day Forecast"
        subtitle="Real-time meteorological data and rainfall forecasts for field planning."
      />

      <form onSubmit={handleSubmit} className="agri-card p-4 mb-6 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            className="agri-input pl-10"
            placeholder="Enter city, district, or town (e.g. Guntur, Warangal, Pune)..."
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          />
        </div>
        <button type="submit" className="agri-btn-primary">
          Fetch Weather
        </button>
      </form>

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {loading ? (
        <LoadingSpinner label="Querying live weather API..." />
      ) : weather ? (
        <div className="space-y-6">
          <div className="agri-card p-6 bg-gradient-to-br from-agri-600 to-emerald-700 text-white border-0">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-xs uppercase tracking-wider text-agri-100 font-semibold">
                  Current Field Conditions
                </p>
                <h2 className="text-2xl font-extrabold mt-1">{weather.location.resolved_name}</h2>
                <p className="text-xs text-agri-100 mt-1">
                  Lat {weather.location.latitude?.toFixed(2)}, Lon {weather.location.longitude?.toFixed(2)} • Updated:{' '}
                  {new Date(weather.fetched_at).toLocaleString()}
                </p>
              </div>
              <div className="text-right">
                <p className="text-5xl font-extrabold">{weather.current.temperature_c}°C</p>
                <p className="text-sm font-medium text-agri-100 mt-1">{weather.current.condition}</p>
              </div>
            </div>

            <div className="mt-6 grid grid-cols-3 gap-4 rounded-2xl bg-white/10 p-4">
              <div className="flex items-center gap-3">
                <Droplets className="h-5 w-5 text-agri-100" />
                <div>
                  <p className="text-xs text-agri-100">Humidity</p>
                  <p className="font-bold text-lg">{weather.current.humidity_pct}%</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <CloudRain className="h-5 w-5 text-agri-100" />
                <div>
                  <p className="text-xs text-agri-100">Rainfall</p>
                  <p className="font-bold text-lg">{weather.current.rainfall_mm} mm</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Wind className="h-5 w-5 text-agri-100" />
                <div>
                  <p className="text-xs text-agri-100">Wind Speed</p>
                  <p className="font-bold text-lg">{weather.current.wind_speed_kmh} km/h</p>
                </div>
              </div>
            </div>

            <p className="mt-4 text-xs text-agri-100">Data Source: {weather.source}</p>
          </div>

          {weather.forecast?.length >= 7 ? (
            <>
              <div className="agri-card p-5">
                <h3 className="text-base font-bold text-slate-900 mb-4">
                  {weather.forecast.length}-Day Temperature & Rain Outlook
                </h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={weather.forecast}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="date" fontSize={12} />
                      <YAxis fontSize={12} />
                      <Tooltip />
                      <Line type="monotone" dataKey="temp_max" name="Max Temp (°C)" stroke="#16a34a" strokeWidth={2.5} />
                      <Line type="monotone" dataKey="temp_min" name="Min Temp (°C)" stroke="#0ea5e9" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7 gap-3">
                {weather.forecast.map((d) => (
                  <div key={d.date} className="agri-card p-4 text-center">
                    <p className="text-xs font-bold text-slate-700">{d.date}</p>
                    <CloudSun className="h-6 w-6 text-agri-600 mx-auto my-2" />
                    <p className="text-xs text-slate-500 min-h-[2rem]">{d.condition}</p>
                    <p className="text-sm font-bold text-slate-900 mt-1">
                      {d.temp_max}° / {d.temp_min}°
                    </p>
                    <div className="mt-2">
                      <Badge tone="blue">{d.precipitation_sum} mm</Badge>
                    </div>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <AlertBanner
              type="warning"
              title="Seven-day forecast unavailable"
              message="The weather provider returned fewer than seven forecast days. Please try again later."
            />
          )}
        </div>
      ) : null}
    </div>
  )
}
