import React, { useEffect, useState } from 'react'
import { RefreshCw, Search, TrendingUp } from 'lucide-react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader } from '../components/UI'

export default function MarketPricesPage() {
  const [prices, setPrices] = useState([])
  const [history, setHistory] = useState([])
  const [crops, setCrops] = useState([])
  const [locations, setLocations] = useState([])
  const [cropFilter, setCropFilter] = useState('')
  const [locationFilter, setLocationFilter] = useState('')
  const [liveConfigured, setLiveConfigured] = useState(false)
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')

  const loadPrices = async () => {
    setLoading(true)
    try {
      const res = await api.get('/market-prices/', {
        params: { crop: cropFilter || undefined, location: locationFilter || undefined },
      })
      setPrices(res.data.results || [])
      setCrops(res.data.available_crops || [])
      setLocations(res.data.available_locations || [])
      setLiveConfigured(Boolean(res.data.live_api_configured))

      const histCrop = cropFilter || (res.data.available_crops?.[0] || '')
      if (histCrop) {
        const hRes = await api.get('/market-prices/history/', {
          params: { crop: histCrop, location: locationFilter || undefined },
        })
        setHistory(hRes.data || [])
      } else {
        setHistory([])
      }
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadPrices()
  }, [cropFilter, locationFilter])

  const handleSync = async () => {
    setSyncing(true)
    setError('')
    setNotice('')
    try {
      const res = await api.post('/market-prices/sync-live/', { crop: cropFilter || undefined })
      setNotice(res.data.detail)
      await loadPrices()
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setSyncing(false)
    }
  }

  return (
    <div>
      <PageHeader
        title="Crop Market Price Monitoring"
        subtitle="Transparent mandi pricing with explicit data source attribution, arrival dates, and historical trends."
        action={
          <button onClick={handleSync} disabled={syncing} className="agri-btn-secondary">
            <RefreshCw className={`h-4 w-4 ${syncing ? 'animate-spin' : ''}`} />
            {syncing ? 'Syncing...' : 'Sync Live Agmarknet'}
          </button>
        }
      />

      {!liveConfigured && (
        <AlertBanner
          type="info"
          title="Historical Reference Dataset Active"
          message="DATA_GOV_API_KEY is not set in backend .env, so live Agmarknet prices are not fetched. Displaying clearly labelled historical reference prices from datasets/sample_market_prices.csv."
        />
      )}
      <AlertBanner type="success" message={notice} onClose={() => setNotice('')} />
      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      <div className="agri-card p-4 mb-6 flex flex-col sm:flex-row gap-3">
        <select className="agri-input sm:w-56" value={cropFilter} onChange={(e) => setCropFilter(e.target.value)}>
          <option value="">All Crops</option>
          {crops.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            className="agri-input pl-10"
            placeholder="Filter by mandi location or state..."
            value={locationFilter}
            onChange={(e) => setLocationFilter(e.target.value)}
          />
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading market prices..." />
      ) : (
        <div className="space-y-6">
          {history.length > 1 && (
            <div className="agri-card p-5">
              <h2 className="text-base font-bold text-slate-900 mb-4 flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-agri-600" />
                Price History ({cropFilter || history[0]?.crop_name}) — INR / Quintal
              </h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={history}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="recorded_date" fontSize={12} />
                    <YAxis fontSize={12} />
                    <Tooltip />
                    <Line type="monotone" dataKey="modal_price" name="Modal Price (₹)" stroke="#16a34a" strokeWidth={2.5} />
                    <Line type="monotone" dataKey="max_price" name="Max Price (₹)" stroke="#0ea5e9" strokeWidth={1.5} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          <div className="agri-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
                  <tr>
                    <th className="px-5 py-3.5">Crop</th>
                    <th className="px-5 py-3.5">Market / State</th>
                    <th className="px-5 py-3.5">Min–Max</th>
                    <th className="px-5 py-3.5">Modal Price</th>
                    <th className="px-5 py-3.5">Date</th>
                    <th className="px-5 py-3.5">Data Source</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {prices.map((p) => (
                    <tr key={p.id} className="hover:bg-slate-50/70">
                      <td className="px-5 py-3.5 font-semibold text-slate-900">
                        {p.crop_name} <span className="text-xs font-normal text-slate-500">({p.variety})</span>
                      </td>
                      <td className="px-5 py-3.5 text-slate-600">{p.market_location}, {p.state}</td>
                      <td className="px-5 py-3.5 text-slate-600">₹{p.min_price} – ₹{p.max_price}</td>
                      <td className="px-5 py-3.5 font-bold text-agri-700">₹{p.modal_price} / Qtl</td>
                      <td className="px-5 py-3.5 text-slate-500">{p.recorded_date}</td>
                      <td className="px-5 py-3.5">
                        <Badge tone={p.is_live_api ? 'green' : 'slate'}>{p.source}</Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
