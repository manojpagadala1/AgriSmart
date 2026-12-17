import React, { useEffect, useState } from 'react'
import { BookOpen, Database, FileText, Search, Sparkles, Trash2, Upload } from 'lucide-react'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, PageHeader } from '../components/UI'

export default function KnowledgeBasePage() {
  const [docs, setDocs] = useState([])
  const [llmStatus, setLlmStatus] = useState(null)
  const [title, setTitle] = useState('')
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [seeding, setSeeding] = useState(false)

  const [query, setQuery] = useState('')
  const [language, setLanguage] = useState('en')
  const [searchResults, setSearchResults] = useState([])
  const [ragAnswer, setRagAnswer] = useState(null)
  const [querying, setQuerying] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const loadDocs = async () => {
    try {
      const res = await api.get('/knowledge-base/documents/')
      setDocs(res.data.documents || [])
      setLlmStatus(res.data.llm_status)
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDocs()
  }, [])

  const handleUpload = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Select a PDF, TXT, or MD agricultural document.')
      return
    }
    setUploading(true)
    setError('')
    const fd = new FormData()
    fd.append('file', file)
    if (title) fd.append('title', title)

    try {
      await api.post('/knowledge-base/documents/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setTitle('')
      setFile(null)
      setNotice('Document extracted, chunked, embedded, and indexed in ChromaDB.')
      await loadDocs()
    } catch (err) {
      setError(extractApiError(err, 'Failed to index document.'))
    } finally {
      setUploading(false)
    }
  }

  const handleSeedDefaults = async () => {
    setSeeding(true)
    setError('')
    try {
      const res = await api.post('/knowledge-base/seed-defaults/')
      setNotice(`Indexed ${res.data.indexed_count} built-in agronomic reference guides into ChromaDB.`)
      await loadDocs()
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setSeeding(false)
    }
  }

  const handleDeleteDoc = async (id) => {
    try {
      await api.delete(`/knowledge-base/documents/${id}/`)
      await loadDocs()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const handleSemanticSearch = async () => {
    if (!query.trim()) return
    setQuerying(true)
    setError('')
    setRagAnswer(null)
    try {
      const res = await api.post('/knowledge-base/search/', { query: query.trim(), top_k: 4 })
      setSearchResults(res.data.results || [])
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setQuerying(false)
    }
  }

  const handleAskRag = async (e) => {
    e.preventDefault()
    if (!query.trim()) return
    setQuerying(true)
    setError('')
    try {
      const res = await api.post('/knowledge-base/ask/', { question: query.trim(), language })
      setRagAnswer(res.data)
      setSearchResults(res.data.sources || [])
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setQuerying(false)
    }
  }

  return (
    <div>
      <PageHeader
        title="RAG Agricultural Knowledge Base"
        subtitle="Upload PDF/TXT manuals, generate vector embeddings in ChromaDB, and query grounded agronomic answers."
        action={
          <button onClick={handleSeedDefaults} disabled={seeding} className="agri-btn-secondary">
            <Database className="h-4 w-4" />
            {seeding ? 'Indexing...' : 'Index Built-in ICAR/IPM Guides'}
          </button>
        }
      />

      <AlertBanner type="success" message={notice} onClose={() => setNotice('')} />
      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload & Indexed Documents */}
        <div className="space-y-5">
          <form onSubmit={handleUpload} className="agri-card p-5 space-y-3">
            <h2 className="font-bold text-slate-900 flex items-center gap-2">
              <Upload className="h-4 w-4 text-agri-600" /> Upload Document
            </h2>
            <input
              type="text"
              className="agri-input"
              placeholder="Document Title (optional)"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
            <input
              type="file"
              accept=".pdf,.txt,.md"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="block w-full text-xs text-slate-600 file:mr-3 file:rounded-xl file:border-0 file:bg-agri-50 file:px-3 file:py-2 file:font-semibold file:text-agri-700"
            />
            <button type="submit" disabled={uploading} className="agri-btn-primary w-full">
              {uploading ? 'Indexing in ChromaDB...' : 'Extract & Index Document'}
            </button>
          </form>

          <div className="agri-card p-5">
            <h2 className="font-bold text-slate-900 mb-3">Indexed Documents ({docs.length})</h2>
            {loading ? (
              <LoadingSpinner label="Loading documents..." />
            ) : docs.length === 0 ? (
              <p className="text-xs text-slate-500">
                No documents indexed yet. Upload a PDF/TXT or click &ldquo;Index Built-in ICAR/IPM Guides&rdquo;.
              </p>
            ) : (
              <div className="space-y-2.5">
                {docs.map((doc) => (
                  <div key={doc.id} className="rounded-xl border border-slate-100 bg-slate-50 p-3 flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="text-sm font-semibold text-slate-900 flex items-center gap-1.5 truncate">
                        <FileText className="h-4 w-4 text-agri-600 shrink-0" /> {doc.title}
                      </p>
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {doc.file_type.toUpperCase()} • {doc.chunk_count} ChromaDB chunks
                      </p>
                    </div>
                    <button onClick={() => handleDeleteDoc(doc.id)} className="text-slate-400 hover:text-rose-600">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Semantic Search & RAG Answer */}
        <div className="lg:col-span-2 space-y-5">
          <form onSubmit={handleAskRag} className="agri-card p-5 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-bold text-slate-900 flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-agri-600" /> Query Knowledge Base (ChromaDB + LLM)
              </h2>
              <select
                className="rounded-lg border border-slate-200 px-2.5 py-1 text-xs"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option value="en">English</option>
                <option value="te">Telugu (తెలుగు)</option>
              </select>
            </div>
            <textarea
              rows={2}
              className="agri-input"
              placeholder="e.g. How does Alternate Wetting and Drying save water in paddy? Or what soil moisture range is ideal for drip-irrigated chilli?"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
            <div className="flex flex-wrap gap-2">
              <button type="submit" disabled={querying} className="agri-btn-primary">
                <Sparkles className="h-4 w-4" /> {querying ? 'Querying...' : 'Ask Grounded RAG'}
              </button>
              <button
                type="button"
                disabled={querying}
                onClick={handleSemanticSearch}
                className="agri-btn-secondary"
              >
                <Search className="h-4 w-4" /> Semantic Vector Search Only
              </button>
            </div>
          </form>

          {ragAnswer && (
            <div className="agri-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-slate-900">RAG Synthesized Answer</h3>
                <Badge tone={ragAnswer.llm_configured ? 'green' : 'amber'}>
                  {ragAnswer.llm_configured ? `${ragAnswer.provider} Grounded` : 'ChromaDB Retrieval Only (No LLM Key)'}
                </Badge>
              </div>
              {ragAnswer.answer ? (
                <div className="rounded-xl bg-agri-50/50 border border-agri-100 p-4 text-sm text-slate-800 whitespace-pre-wrap">
                  {ragAnswer.answer}
                </div>
              ) : (
                <AlertBanner type="warning" message={ragAnswer.detail} />
              )}
            </div>
          )}

          {searchResults.length > 0 && (
            <div className="agri-card p-5 space-y-3">
              <h3 className="font-bold text-slate-900">Retrieved ChromaDB Source Passages</h3>
              <div className="space-y-3">
                {searchResults.map((src, i) => (
                  <div key={i} className="rounded-xl border border-slate-200 p-4 bg-slate-50/60">
                    <div className="flex items-center justify-between gap-2 mb-1.5">
                      <span className="text-xs font-bold text-agri-800">
                        {src.title} • Page {src.page}
                      </span>
                      <Badge tone="green">{src.similarity_pct}% similarity</Badge>
                    </div>
                    <p className="text-xs text-slate-700 leading-relaxed">{src.content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
