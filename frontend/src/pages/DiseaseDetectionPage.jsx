import React, { useEffect, useState } from 'react'
import { AlertTriangle, Microscope, Trash2, Upload } from 'lucide-react'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader } from '../components/UI'

export default function DiseaseDetectionPage() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [cropLabel, setCropLabel] = useState('')
  const [notes, setNotes] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState(null)
  const [history, setHistory] = useState([])
  const [weightsPresent, setWeightsPresent] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadHistory = async () => {
    try {
      const res = await api.get('/disease-detection/history/')
      setHistory(res.data.results || [])
      setWeightsPresent(Boolean(res.data.trained_weights_present))
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadHistory()
  }, [])

  const onFileChange = (e) => {
    const f = e.target.files?.[0]
    if (!f) return
    setFile(f)
    setPreview(URL.createObjectURL(f))
  }

  const handleAnalyze = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Please select a plant leaf image (JPG, PNG, or WEBP).')
      return
    }
    setSubmitting(true)
    setError('')
    const formData = new FormData()
    formData.append('image', file)
    if (cropLabel) formData.append('crop_label', cropLabel)
    if (notes) formData.append('notes', notes)

    try {
      const res = await api.post('/disease-detection/predict/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResult(res.data.analysis)
      setFile(null)
      setPreview('')
      setCropLabel('')
      setNotes('')
      await loadHistory()
    } catch (err) {
      setError(extractApiError(err, 'Failed to analyze leaf image.'))
    } finally {
      setSubmitting(false)
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this saved scan?')) return
    try {
      await api.delete(`/disease-detection/history/${id}/`)
      await loadHistory()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  return (
    <div>
      <PageHeader
        title="AI Plant Disease Detection"
        subtitle="OpenCV leaf image preprocessing + PyTorch MobileNetV2 classification pipeline."
      />

      {!weightsPresent && (
        <AlertBanner
          type="warning"
          title="Demo / Untrained Model Notice"
          message="No trained PlantVillage PyTorch weights (.pth) are currently loaded on the backend. Uploaded leaf images undergo real OpenCV preprocessing and HSV chlorosis/necrosis inspection, and are explicitly marked as Demo / Not a Verified Diagnosis."
        />
      )}

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 mb-8">
        <form onSubmit={handleAnalyze} className="agri-card p-6 lg:col-span-2 space-y-4">
          <h2 className="font-bold text-slate-900">Upload Leaf Image</h2>
          <label className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-agri-300 bg-agri-50/40 p-6 cursor-pointer hover:bg-agri-50 transition">
            {preview ? (
              <img src={preview} alt="Leaf preview" className="max-h-48 rounded-xl object-contain" />
            ) : (
              <>
                <Upload className="h-8 w-8 text-agri-600 mb-2" />
                <span className="text-sm font-semibold text-slate-800">Click to select leaf photo</span>
                <span className="text-xs text-slate-500 mt-1">JPG, PNG, WEBP up to 10 MB</span>
              </>
            )}
            <input type="file" accept=".jpg,.jpeg,.png,.webp" onChange={onFileChange} className="hidden" />
          </label>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Crop Name (Optional)</label>
            <input
              type="text"
              className="agri-input"
              placeholder="e.g. Tomato, Rice, Cotton"
              value={cropLabel}
              onChange={(e) => setCropLabel(e.target.value)}
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Field Notes</label>
            <textarea
              rows={2}
              className="agri-input"
              placeholder="Observed leaf spots, wilting, or moisture notes..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>

          <button type="submit" disabled={submitting} className="agri-btn-primary w-full py-3">
            <Microscope className="h-4 w-4" />
            {submitting ? 'Processing with OpenCV & PyTorch...' : 'Analyze & Save Inspection'}
          </button>
        </form>

        <div className="lg:col-span-3">
          {result ? (
            <div className="agri-card p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-lg font-bold text-slate-900">Inspection Result</h2>
                <Badge tone={result.is_trained_model ? 'green' : 'amber'}>
                  {result.is_trained_model ? 'Trained PyTorch Model' : 'OpenCV Demo (Untrained Weights)'}
                </Badge>
              </div>

              <div className="rounded-xl bg-slate-50 border border-slate-200 p-4">
                <p className="text-xs font-semibold uppercase text-slate-500">Output</p>
                <p className="text-lg font-bold text-slate-900 mt-1">{result.predicted_condition}</p>
                {result.confidence_pct !== null && (
                  <p className="text-sm text-agri-700 font-semibold mt-1">
                    Confidence: {result.confidence_pct}%
                  </p>
                )}
                <p className="text-xs text-slate-500 mt-1">Pipeline: {result.model_architecture}</p>
              </div>

              <div>
                <h3 className="text-sm font-bold text-slate-900 mb-2">OpenCV Preprocessing & HSV Metrics</h3>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                  <div className="rounded-xl bg-agri-50 p-3">
                    <p className="text-slate-500">Healthy Green</p>
                    <p className="font-bold text-agri-800">{result.opencv_preprocessing?.healthy_green_pct}%</p>
                  </div>
                  <div className="rounded-xl bg-amber-50 p-3">
                    <p className="text-slate-500">Yellow Chlorosis</p>
                    <p className="font-bold text-amber-800">{result.opencv_preprocessing?.yellow_chlorosis_pct}%</p>
                  </div>
                  <div className="rounded-xl bg-rose-50 p-3">
                    <p className="text-slate-500">Brown Necrotic</p>
                    <p className="font-bold text-rose-800">{result.opencv_preprocessing?.brown_necrotic_pct}%</p>
                  </div>
                  <div className="rounded-xl bg-slate-100 p-3">
                    <p className="text-slate-500">Sharpness</p>
                    <p className="font-bold text-slate-800">{result.opencv_preprocessing?.laplacian_sharpness}</p>
                  </div>
                </div>
              </div>

              <div>
                <h3 className="text-sm font-bold text-slate-900 mb-1.5">Care Guidance</h3>
                <ul className="list-disc pl-5 text-sm text-slate-600 space-y-1">
                  {result.care_guidance.map((g, i) => (
                    <li key={i}>{g}</li>
                  ))}
                </ul>
              </div>

              <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900 flex gap-2">
                <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                <span>{result.disclaimer}</span>
              </div>
            </div>
          ) : (
            <div className="agri-card p-10 text-center text-slate-500 h-full flex flex-col justify-center">
              <Microscope className="h-10 w-10 text-agri-500 mx-auto mb-3" />
              <p className="font-semibold text-slate-900">Upload a Leaf Photo to Begin</p>
              <p className="text-sm mt-1">
                Images are validated for format and size, resized for OpenCV analysis, and saved to your inspection history.
              </p>
            </div>
          )}
        </div>
      </div>

      <div className="agri-card p-6">
        <h2 className="text-base font-bold text-slate-900 mb-4">Saved Inspection History</h2>
        {loading ? (
          <LoadingSpinner label="Loading saved scans..." />
        ) : history.length === 0 ? (
          <p className="text-sm text-slate-500">No leaf inspections saved yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {history.map((item) => (
              <div key={item.id} className="rounded-xl border border-slate-200 p-4 flex gap-3">
                {item.image_url && (
                  <img
                    src={item.image_url}
                    alt={item.predicted_condition}
                    className="h-20 w-20 rounded-xl object-cover border border-slate-200 shrink-0"
                  />
                )}
                <div className="min-w-0 flex-1">
                  <div className="flex items-start justify-between gap-1">
                    <p className="text-sm font-bold text-slate-900 truncate">
                      {item.crop_label || 'Leaf Sample'}
                    </p>
                    <button onClick={() => handleDelete(item.id)} className="text-rose-500 hover:text-rose-700">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                  <p className="text-xs text-slate-700 mt-1 line-clamp-2">{item.predicted_condition}</p>
                  <div className="mt-2 flex items-center gap-2">
                    <Badge tone={item.is_trained_model ? 'green' : 'amber'}>
                      {item.is_trained_model ? `${item.confidence_pct}%` : 'Demo'}
                    </Badge>
                    <span className="text-[11px] text-slate-400">
                      {new Date(item.created_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
