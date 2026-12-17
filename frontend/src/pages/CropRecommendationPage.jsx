import React, { useEffect, useState } from 'react'
import { CheckCircle2, FlaskConical, Sparkles } from 'lucide-react'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, PageHeader } from '../components/UI'

export default function CropRecommendationPage() {
  const [tab, setTab] = useState('crop')
  const [farms, setFarms] = useState([])
  const [modelMeta, setModelMeta] = useState(null)
  const [cropForm, setCropForm] = useState({
    farm: '',
    nitrogen: '85',
    phosphorus: '48',
    potassium: '42',
    temperature: '25.5',
    humidity: '81.0',
    ph: '6.5',
    rainfall: '215',
    location: 'Guntur, Andhra Pradesh',
    season: 'Kharif',
  })
  const [cropResult, setCropResult] = useState(null)
  const [cropLoading, setCropLoading] = useState(false)

  const [fertForm, setFertForm] = useState({
    crop_name: 'Rice',
    nitrogen: '42',
    phosphorus: '22',
    potassium: '40',
    ph: '5.3',
  })
  const [fertResult, setFertResult] = useState(null)
  const [fertLoading, setFertLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const load = async () => {
      try {
        const [fRes, rRes] = await Promise.all([
          api.get('/farms/'),
          api.get('/recommendations/crop/'),
        ])
        setFarms(fRes.data.results || fRes.data)
        setModelMeta(rRes.data.model_metadata)
      } catch (err) {
        setError(extractApiError(err))
      }
    }
    load()
  }, [])

  const handlePredictCrop = async (e) => {
    e.preventDefault()
    setCropLoading(true)
    setError('')
    try {
      const res = await api.post('/recommendations/crop/', {
        ...cropForm,
        farm: cropForm.farm ? Number(cropForm.farm) : null,
        nitrogen: parseFloat(cropForm.nitrogen),
        phosphorus: parseFloat(cropForm.phosphorus),
        potassium: parseFloat(cropForm.potassium),
        temperature: parseFloat(cropForm.temperature),
        humidity: parseFloat(cropForm.humidity),
        ph: parseFloat(cropForm.ph),
        rainfall: parseFloat(cropForm.rainfall),
      })
      setCropResult(res.data)
    } catch (err) {
      setError(extractApiError(err, 'Failed to generate crop recommendations.'))
    } finally {
      setCropLoading(false)
    }
  }

  const handleRecommendFertilizer = async (e) => {
    e.preventDefault()
    setFertLoading(true)
    setError('')
    try {
      const payload = {
        crop_name: fertForm.crop_name,
        nitrogen: fertForm.nitrogen === '' ? null : parseFloat(fertForm.nitrogen),
        phosphorus: fertForm.phosphorus === '' ? null : parseFloat(fertForm.phosphorus),
        potassium: fertForm.potassium === '' ? null : parseFloat(fertForm.potassium),
        ph: fertForm.ph === '' ? null : parseFloat(fertForm.ph),
      }
      const res = await api.post('/recommendations/fertilizer/', payload)
      setFertResult(res.data)
    } catch (err) {
      setError(extractApiError(err, 'Please enter all required soil test values.'))
      setFertResult(null)
    } finally {
      setFertLoading(false)
    }
  }

  return (
    <div>
      <PageHeader
        title="AI Crop & Fertilizer Advisory"
        subtitle="Scikit-learn RandomForest crop matching and ICAR/FAO soil-test fertilizer guidance."
      />

      <div className="flex gap-2 mb-6">
        <button
          onClick={() => setTab('crop')}
          className={tab === 'crop' ? 'agri-btn-primary' : 'agri-btn-secondary'}
        >
          <Sparkles className="h-4 w-4" /> Crop Recommendation (ML)
        </button>
        <button
          onClick={() => setTab('fertilizer')}
          className={tab === 'fertilizer' ? 'agri-btn-primary' : 'agri-btn-secondary'}
        >
          <FlaskConical className="h-4 w-4" /> Fertilizer Recommendation
        </button>
      </div>

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {tab === 'crop' ? (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          <form onSubmit={handlePredictCrop} className="agri-card p-6 lg:col-span-2 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-bold text-slate-900">Soil & Climate Parameters</h2>
              {modelMeta?.trained && (
                <Badge tone="green">
                  CV Acc: {(modelMeta.cv_5fold_mean_accuracy * 100).toFixed(1)}%
                </Badge>
              )}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Link Farm (Optional)</label>
              <select
                className="agri-input"
                value={cropForm.farm}
                onChange={(e) => setCropForm({ ...cropForm, farm: e.target.value })}
              >
                <option value="">No specific farm</option>
                {farms.map((f) => (
                  <option key={f.id} value={f.id}>{f.name} ({f.location})</option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">N (kg/ha)</label>
                <input type="number" step="0.1" required className="agri-input" value={cropForm.nitrogen} onChange={(e) => setCropForm({ ...cropForm, nitrogen: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">P (kg/ha)</label>
                <input type="number" step="0.1" required className="agri-input" value={cropForm.phosphorus} onChange={(e) => setCropForm({ ...cropForm, phosphorus: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">K (kg/ha)</label>
                <input type="number" step="0.1" required className="agri-input" value={cropForm.potassium} onChange={(e) => setCropForm({ ...cropForm, potassium: e.target.value })} />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Temperature (°C)</label>
                <input type="number" step="0.1" required className="agri-input" value={cropForm.temperature} onChange={(e) => setCropForm({ ...cropForm, temperature: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Humidity (%)</label>
                <input type="number" step="0.1" required className="agri-input" value={cropForm.humidity} onChange={(e) => setCropForm({ ...cropForm, humidity: e.target.value })} />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Soil pH</label>
                <input type="number" step="0.1" min="0" max="14" required className="agri-input" value={cropForm.ph} onChange={(e) => setCropForm({ ...cropForm, ph: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Rainfall (mm)</label>
                <input type="number" step="0.1" required className="agri-input" value={cropForm.rainfall} onChange={(e) => setCropForm({ ...cropForm, rainfall: e.target.value })} />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Location</label>
                <input type="text" className="agri-input" value={cropForm.location} onChange={(e) => setCropForm({ ...cropForm, location: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Season</label>
                <select className="agri-input" value={cropForm.season} onChange={(e) => setCropForm({ ...cropForm, season: e.target.value })}>
                  <option value="Kharif">Kharif</option>
                  <option value="Rabi">Rabi</option>
                  <option value="Zaid">Zaid</option>
                  <option value="Perennial">Perennial</option>
                </select>
              </div>
            </div>

            <button type="submit" disabled={cropLoading} className="agri-btn-primary w-full py-3">
              {cropLoading ? 'Running ML Inference...' : 'Predict Best Crops'}
            </button>
          </form>

          <div className="lg:col-span-3 space-y-5">
            {cropResult ? (
              <>
                <div className="agri-card p-6">
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
                    <h2 className="text-lg font-bold text-slate-900">Top Recommended Crops</h2>
                    <span className="text-xs text-slate-500">
                      Model: {cropResult.model_info?.algorithm} • Test Acc:{' '}
                      {(cropResult.model_info?.test_accuracy * 100).toFixed(2)}%
                    </span>
                  </div>
                  <div className="space-y-4">
                    {cropResult.recommendations.map((rec, idx) => (
                      <div
                        key={rec.crop}
                        className={`rounded-2xl border p-4 ${
                          idx === 0 ? 'border-agri-300 bg-agri-50/50' : 'border-slate-200 bg-white'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <h3 className="text-base font-bold text-slate-900">
                            #{idx + 1} {rec.crop}
                          </h3>
                          <Badge tone={idx === 0 ? 'green' : 'slate'}>
                            {rec.confidence_pct}% Confidence
                          </Badge>
                        </div>
                        <ul className="mt-2.5 space-y-1 text-xs text-slate-600">
                          {rec.reasons.map((r, i) => (
                            <li key={i} className="flex items-start gap-1.5">
                              <CheckCircle2 className="h-3.5 w-3.5 text-agri-600 shrink-0 mt-0.5" />
                              <span>{r}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="agri-card p-5 space-y-3">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">Soil Suitability</h3>
                    <p className="text-sm text-slate-600 mt-1">{cropResult.soil_suitability}</p>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">Suggestions for Further Analysis</h3>
                    <ul className="mt-1 list-disc pl-5 text-sm text-slate-600 space-y-1">
                      {cropResult.suggestions_for_further_analysis.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </>
            ) : (
              <div className="agri-card p-10 text-center text-slate-500">
                <Sparkles className="h-10 w-10 text-agri-500 mx-auto mb-3" />
                <p className="font-semibold text-slate-900">Ready for Soil & Climate Analysis</p>
                <p className="text-sm mt-1">
                  Submit NPK, pH, temperature, humidity, and rainfall to receive ML-backed crop predictions with agronomic reasoning.
                </p>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          <form onSubmit={handleRecommendFertilizer} className="agri-card p-6 lg:col-span-2 space-y-4">
            <h2 className="font-bold text-slate-900">Soil NPK & pH Input</h2>
            <p className="text-xs text-slate-500">
              All four values (N, P, K, pH) are required for complete nutrient guidance; missing inputs will be requested explicitly.
            </p>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Target Crop</label>
              <input type="text" className="agri-input" value={fertForm.crop_name} onChange={(e) => setFertForm({ ...fertForm, crop_name: e.target.value })} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Nitrogen (N kg/ha)</label>
                <input type="number" step="0.1" className="agri-input" value={fertForm.nitrogen} onChange={(e) => setFertForm({ ...fertForm, nitrogen: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Phosphorus (P kg/ha)</label>
                <input type="number" step="0.1" className="agri-input" value={fertForm.phosphorus} onChange={(e) => setFertForm({ ...fertForm, phosphorus: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Potassium (K kg/ha)</label>
                <input type="number" step="0.1" className="agri-input" value={fertForm.potassium} onChange={(e) => setFertForm({ ...fertForm, potassium: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">Soil pH</label>
                <input type="number" step="0.1" min="0" max="14" className="agri-input" value={fertForm.ph} onChange={(e) => setFertForm({ ...fertForm, ph: e.target.value })} />
              </div>
            </div>
            <button type="submit" disabled={fertLoading} className="agri-btn-primary w-full py-3">
              {fertLoading ? 'Analyzing Soil...' : 'Get Fertilizer Guidance'}
            </button>
          </form>

          <div className="lg:col-span-3 space-y-4">
            {fertResult ? (
              <div className="agri-card p-6 space-y-4">
                <h2 className="text-lg font-bold text-slate-900">
                  Agronomic Nutrient Guidance ({fertResult.crop_name})
                </h2>
                <div className="space-y-3">
                  {fertResult.guidance.map((g) => (
                    <div key={g.parameter} className="rounded-xl border border-slate-200 p-4">
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="font-bold text-slate-900">{g.parameter}</span>
                        <Badge tone={g.status === 'Optimal' || g.status === 'Favorable' ? 'green' : 'amber'}>
                          {g.status}
                        </Badge>
                      </div>
                      <p className="text-sm font-medium text-slate-800">{g.recommendation}</p>
                      <p className="text-xs text-slate-600 mt-1.5">
                        <b>Why:</b> {g.why}
                      </p>
                      <p className="text-[11px] text-slate-400 mt-1">Reference: {g.reference}</p>
                    </div>
                  ))}
                </div>
                <AlertBanner type="info" title="Dosage Integrity Note" message={fertResult.dosage_disclaimer} />
              </div>
            ) : (
              <div className="agri-card p-10 text-center text-slate-500">
                <FlaskConical className="h-10 w-10 text-agri-500 mx-auto mb-3" />
                <p className="font-semibold text-slate-900">Evidence-Based Nutrient Guidance</p>
                <p className="text-sm mt-1">
                  Enter soil N, P, K, and pH to receive ICAR/FAO-referenced recommendations without fabricated chemical dosages.
                </p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
