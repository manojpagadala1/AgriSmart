import React, { useEffect, useState } from 'react'
import { AlertTriangle, Bot, Camera, ImagePlus, MessageSquarePlus, Microscope, Send, Trash2, X } from 'lucide-react'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader } from '../components/UI'

export default function AssistantPage() {
  const [statusInfo, setStatusInfo] = useState(null)
  const [sessions, setSessions] = useState([])
  const [activeSession, setActiveSession] = useState(null)
  const [message, setMessage] = useState('')
  const [imageFile, setImageFile] = useState(null)
  const [imagePreview, setImagePreview] = useState('')
  const [imageAnalysis, setImageAnalysis] = useState(null)
  const [analyzingImage, setAnalyzingImage] = useState(false)
  const [language, setLanguage] = useState('en')
  const [useRag, setUseRag] = useState(true)
  const [includeContext, setIncludeContext] = useState(true)
  const [sending, setSending] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadSessions = async () => {
    try {
      const [stRes, sRes] = await Promise.all([
        api.get('/assistant/status/'),
        api.get('/assistant/sessions/'),
      ])
      setStatusInfo(stRes.data)
      const list = sRes.data.results || sRes.data
      setSessions(list)
      if (!activeSession && list.length > 0) {
        setActiveSession(list[0])
      }
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadSessions()
  }, [])

  useEffect(() => {
    return () => {
      if (imagePreview) URL.revokeObjectURL(imagePreview)
    }
  }, [imagePreview])

  const startNewChat = () => {
    setActiveSession(null)
    setError('')
  }

  const deleteSession = async (id, e) => {
    e.stopPropagation()
    try {
      await api.delete(`/assistant/sessions/${id}/`)
      if (activeSession?.id === id) setActiveSession(null)
      await loadSessions()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const handleSend = async (e) => {
    e.preventDefault()
    if (!message.trim()) return
    setSending(true)
    setError('')
    try {
      const res = await api.post('/assistant/chat/', {
        message: message.trim(),
        language,
        session_id: activeSession?.id || null,
        use_rag: useRag,
        include_farm_context: includeContext,
      })
      setActiveSession(res.data.session)
      setMessage('')
      await loadSessions()
    } catch (err) {
      setError(extractApiError(err, 'Failed to get AI assistant response.'))
    } finally {
      setSending(false)
    }
  }

  const handleImageChange = (e) => {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      setError('Choose a JPG, PNG, or WEBP image to scan.')
      return
    }
    if (file.size > 10 * 1024 * 1024) {
      setError('Image must be 10 MB or smaller.')
      return
    }
    setError('')
    setImageAnalysis(null)
    setImageFile(file)
    setImagePreview(URL.createObjectURL(file))
  }

  const handleImageAnalyze = async () => {
    if (!imageFile) return
    setAnalyzingImage(true)
    setError('')
    const formData = new FormData()
    formData.append('image', imageFile)
    try {
      const res = await api.post('/disease-detection/predict/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setImageAnalysis(res.data.analysis)
      setImageFile(null)
      setImagePreview('')
    } catch (err) {
      setError(extractApiError(err, 'Could not scan this photo. Please try another image.'))
    } finally {
      setAnalyzingImage(false)
    }
  }

  const clearImage = () => {
    setImageFile(null)
    setImagePreview('')
    setImageAnalysis(null)
  }

  return (
    <div>
      <PageHeader
        title="AI Farming Assistant"
        subtitle="Bilingual (English & Telugu) agricultural consultation powered by LangChain & real LLM APIs."
        action={
          <button onClick={startNewChat} className="agri-btn-primary">
            <MessageSquarePlus className="h-4 w-4" /> New Consultation
          </button>
        }
      />

      {statusInfo && !statusInfo.configured && (
        <AlertBanner
          type="warning"
          title="Configure an AI provider to enable replies"
          message={`Provider '${statusInfo.provider}' is not configured. Add ${statusInfo.required_env} to the project root .env or backend/.env, then restart Django. Get a key from your provider; never paste it into the chat or frontend. AI replies are not simulated.`}
        />
      )}

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {loading ? (
        <LoadingSpinner label="Loading assistant workspace..." />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Conversation History Sidebar */}
          <div className="agri-card p-4 lg:col-span-1 space-y-3 h-fit">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Conversation History
            </h2>
            {sessions.length === 0 ? (
              <p className="text-xs text-slate-400">No saved conversations yet.</p>
            ) : (
              <div className="space-y-1.5 max-h-96 overflow-y-auto">
                {sessions.map((s) => (
                  <div
                    key={s.id}
                    onClick={() => setActiveSession(s)}
                    className={`flex items-center justify-between rounded-xl px-3 py-2.5 text-xs cursor-pointer transition ${
                      activeSession?.id === s.id
                        ? 'bg-agri-50 text-agri-900 font-semibold border border-agri-200'
                        : 'hover:bg-slate-50 text-slate-700'
                    }`}
                  >
                    <span className="truncate pr-2">{s.title}</span>
                    <button
                      onClick={(e) => deleteSession(s.id, e)}
                      className="text-slate-400 hover:text-rose-600 shrink-0"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Chat Pane */}
          <div className="agri-card lg:col-span-3 flex flex-col min-h-[540px]">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-5 py-3.5">
              <div className="flex items-center gap-2">
                <Bot className="h-5 w-5 text-agri-600" />
                <span className="font-bold text-slate-900 text-sm">
                  {activeSession ? activeSession.title : 'New Farming Consultation'}
                </span>
                {statusInfo?.configured && (
                  <Badge tone="green">
                    {statusInfo.provider}: {statusInfo.model}
                  </Badge>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-3 text-xs">
                <select
                  className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-medium"
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                >
                  <option value="en">English</option>
                  <option value="te">Telugu (తెలుగు)</option>
                </select>
                <label className="flex items-center gap-1.5 text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={includeContext}
                    onChange={(e) => setIncludeContext(e.target.checked)}
                    className="rounded text-agri-600"
                  />
                  Farm Context
                </label>
                <label className="flex items-center gap-1.5 text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={useRag}
                    onChange={(e) => setUseRag(e.target.checked)}
                    className="rounded text-agri-600"
                  />
                  Use RAG Docs
                </label>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-5 space-y-4">
              {!activeSession?.messages?.length ? (
                <div className="py-12 text-center text-slate-500">
                  <Bot className="h-10 w-10 text-agri-500 mx-auto mb-3" />
                  <p className="font-semibold text-slate-900">Ask an Agronomy Question</p>
                  <p className="text-sm mt-1 max-w-md mx-auto">
                    Ask in English or Telugu about soil pH correction, paddy water management, drip irrigation, or pest scouting.
                  </p>
                </div>
              ) : (
                activeSession.messages.map((m) => (
                  <div
                    key={m.id}
                    className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                        m.role === 'user'
                          ? 'bg-agri-600 text-white'
                          : 'bg-slate-100 text-slate-900 border border-slate-200'
                      }`}
                    >
                      {m.content}
                      {m.sources?.length > 0 && (
                        <div className="mt-2 pt-2 border-t border-slate-200/70 text-[11px] text-slate-600">
                          <b>Sources:</b> {m.sources.map((src) => `${src.title} (p.${src.page})`).join(', ')}
                        </div>
                      )}
                    </div>
                  </div>
                ))
              )}
              {imagePreview && (
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
                  <div className="flex items-start gap-3">
                    <img src={imagePreview} alt="Selected plant photo" className="h-24 w-24 rounded-lg object-cover" />
                    <div className="flex-1">
                      <p className="text-sm font-semibold text-slate-800">Photo ready to scan</p>
                      <p className="text-xs text-slate-500 mt-1">{imageFile?.name}</p>
                      <button
                        type="button"
                        onClick={handleImageAnalyze}
                        disabled={analyzingImage}
                        className="agri-btn-primary mt-3"
                      >
                        <Microscope className="h-4 w-4" />
                        {analyzingImage ? 'Scanning photo...' : 'Scan photo'}
                      </button>
                    </div>
                    <button type="button" onClick={clearImage} aria-label="Remove selected photo" className="text-slate-500 hover:text-rose-600">
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              )}
              {imageAnalysis && (
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-4" role="status">
                  <div className="flex items-center gap-2">
                    <Microscope className="h-4 w-4 text-amber-800" />
                    <p className="text-sm font-bold text-amber-950">Plant photo analysis</p>
                    <Badge tone={imageAnalysis.is_trained_model ? 'green' : 'amber'}>
                      {imageAnalysis.vision_analysis
                        ? `Local AI vision: ${imageAnalysis.vision_model}`
                        : imageAnalysis.is_trained_model
                          ? 'Trained disease model'
                          : 'OpenCV demo screening'}
                    </Badge>
                  </div>
                  {imageAnalysis.vision_analysis && (
                    <p className="mt-2 whitespace-pre-wrap text-sm text-slate-800">
                      <strong>AI visual observations:</strong> {imageAnalysis.vision_analysis}
                    </p>
                  )}
                  {imageAnalysis.vision_error && (
                    <p className="mt-2 text-sm text-rose-800">
                      Photo AI was unavailable: {imageAnalysis.vision_error}
                    </p>
                  )}
                  <p className="mt-2 text-sm font-semibold text-slate-900">{imageAnalysis.predicted_condition}</p>
                  {imageAnalysis.care_guidance?.length > 0 && (
                    <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">
                      {imageAnalysis.care_guidance.map((guidance, index) => (
                        <li key={index}>{guidance}</li>
                      ))}
                    </ul>
                  )}
                  {!imageAnalysis.is_trained_model && (
                    <p className="mt-3 flex gap-2 border-t border-amber-200 pt-3 text-xs text-amber-950">
                      <AlertTriangle className="h-4 w-4 shrink-0" />
                      {imageAnalysis.vision_analysis
                        ? 'AI visual screening can be inaccurate and is not a confirmed diagnosis.'
                        : 'This is color/spot screening only, not a confirmed diagnosis.'}{' '}
                      Confirm symptoms with a local agricultural extension officer before treatment.
                    </p>
                  )}
                </div>
              )}
            </div>

            <form onSubmit={handleSend} className="border-t border-slate-100 p-4 space-y-3">
              <div className="flex gap-2">
                <label className="agri-btn-secondary cursor-pointer">
                  <Camera className="h-4 w-4" /> Take photo
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    capture="environment"
                    onChange={handleImageChange}
                    className="sr-only"
                    aria-label="Take a plant photo"
                  />
                </label>
                <label className="agri-btn-secondary cursor-pointer">
                  <ImagePlus className="h-4 w-4" /> Upload photo
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    onChange={handleImageChange}
                    className="sr-only"
                    aria-label="Upload a plant photo"
                  />
                </label>
                <span className="self-center text-xs text-slate-500">JPG, PNG, WEBP · max 10 MB · saved to scan history</span>
              </div>
              <div className="flex gap-2">
                <input
                  type="text"
                  className="agri-input flex-1"
                  placeholder={
                    language === 'te'
                      ? 'తెలుగులో లేదా ఇంగ్లీష్‌లో వ్యవసాయ ప్రశ్న అడగండి...'
                      : 'Ask about crops, soil NPK, irrigation, or pest care...'
                  }
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                />
                <button type="submit" disabled={sending} className="agri-btn-primary px-5">
                  <Send className="h-4 w-4" />
                  {sending ? 'Sending...' : 'Send'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
