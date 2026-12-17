import React, { useEffect, useState } from 'react'
import { Plus, Trash2, TrendingDown, TrendingUp, Wallet } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { extractApiError } from '../services/api'
import { AlertBanner, Badge, LoadingSpinner, Modal, PageHeader, StatCard } from '../components/UI'

const CATEGORIES = [
  ['seeds', 'Seeds & Saplings'],
  ['fertilizer', 'Fertilizers & Nutrients'],
  ['pesticides', 'Crop Protection'],
  ['labor', 'Labor'],
  ['irrigation', 'Irrigation & Power'],
  ['equipment', 'Equipment & Fuel'],
  ['crop_sale', 'Crop Sale'],
  ['subsidy', 'Subsidy / Grant'],
  ['other', 'Other'],
]

export default function FinancePage() {
  const [transactions, setTransactions] = useState([])
  const [summary, setSummary] = useState(null)
  const [farms, setFarms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [form, setForm] = useState({
    transaction_type: 'expense',
    category: 'seeds',
    title: '',
    amount: '',
    transaction_date: new Date().toISOString().slice(0, 10),
    farm: '',
    notes: '',
  })

  const loadData = async () => {
    try {
      const [tRes, sRes, fRes] = await Promise.all([
        api.get('/finance/'),
        api.get('/finance/summary/'),
        api.get('/farms/'),
      ])
      setTransactions(tRes.data.results || tRes.data)
      setSummary(sRes.data)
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

  const handleSave = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/finance/', {
        ...form,
        farm: form.farm ? Number(form.farm) : null,
        amount: parseFloat(form.amount),
      })
      setModalOpen(false)
      setForm({
        transaction_type: 'expense',
        category: 'seeds',
        title: '',
        amount: '',
        transaction_date: new Date().toISOString().slice(0, 10),
        farm: '',
        notes: '',
      })
      await loadData()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this transaction?')) return
    try {
      await api.delete(`/finance/${id}/`)
      await loadData()
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  return (
    <div>
      <PageHeader
        title="Financial Management"
        subtitle="Track farm expenses, crop sales, revenue, profit/loss, and monthly analytics."
        action={
          <button onClick={() => setModalOpen(true)} className="agri-btn-primary">
            <Plus className="h-4 w-4" /> Add Transaction
          </button>
        }
      />

      <AlertBanner type="error" message={error} onClose={() => setError('')} />

      {loading ? (
        <LoadingSpinner label="Loading financial ledger..." />
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <StatCard
              title="Total Revenue"
              value={`₹${Number(summary?.total_revenue || 0).toLocaleString()}`}
              icon={TrendingUp}
              accent="green"
            />
            <StatCard
              title="Total Expenses"
              value={`₹${Number(summary?.total_expenses || 0).toLocaleString()}`}
              icon={TrendingDown}
              accent="amber"
            />
            <StatCard
              title="Net Profit / Loss"
              value={`₹${Number(summary?.net_profit_loss || 0).toLocaleString()}`}
              subtitle={summary?.is_profitable ? 'Net Profit' : 'Net Loss'}
              icon={Wallet}
              accent={summary?.is_profitable ? 'green' : 'rose'}
            />
          </div>

          {summary?.monthly_analytics?.length > 0 && (
            <div className="agri-card p-5">
              <h2 className="text-base font-bold text-slate-900 mb-4">Monthly Income vs Expenses</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={summary.monthly_analytics}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="month" fontSize={12} />
                    <YAxis fontSize={12} />
                    <Tooltip />
                    <Bar dataKey="income" name="Revenue (₹)" fill="#16a34a" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="expenses" name="Expenses (₹)" fill="#f97316" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          <div className="agri-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
                  <tr>
                    <th className="px-5 py-3.5">Date</th>
                    <th className="px-5 py-3.5">Title</th>
                    <th className="px-5 py-3.5">Category</th>
                    <th className="px-5 py-3.5">Farm</th>
                    <th className="px-5 py-3.5">Type</th>
                    <th className="px-5 py-3.5 text-right">Amount</th>
                    <th className="px-5 py-3.5"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {transactions.map((tx) => (
                    <tr key={tx.id}>
                      <td className="px-5 py-3.5 text-slate-500">{tx.transaction_date}</td>
                      <td className="px-5 py-3.5 font-semibold text-slate-900">{tx.title}</td>
                      <td className="px-5 py-3.5 text-slate-600 capitalize">{tx.category.replace('_', ' ')}</td>
                      <td className="px-5 py-3.5 text-slate-500">{tx.farm_name || 'General'}</td>
                      <td className="px-5 py-3.5">
                        <Badge tone={tx.transaction_type === 'income' ? 'green' : 'amber'}>
                          {tx.transaction_type}
                        </Badge>
                      </td>
                      <td className={`px-5 py-3.5 text-right font-bold ${tx.transaction_type === 'income' ? 'text-agri-700' : 'text-slate-900'}`}>
                        {tx.transaction_type === 'income' ? '+' : '-'}₹{Number(tx.amount).toLocaleString()}
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <button onClick={() => handleDelete(tx.id)} className="text-rose-500 hover:text-rose-700">
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      <Modal open={modalOpen} title="Record Expense or Income" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Type</label>
              <select
                className="agri-input"
                value={form.transaction_type}
                onChange={(e) =>
                  setForm({
                    ...form,
                    transaction_type: e.target.value,
                    category: e.target.value === 'income' ? 'crop_sale' : 'seeds',
                  })
                }
              >
                <option value="expense">Expense</option>
                <option value="income">Income (Crop Sale / Grant)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Category</label>
              <select className="agri-input" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {CATEGORIES.map(([val, label]) => <option key={val} value={val}>{label}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Title *</label>
            <input type="text" required className="agri-input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Amount (₹) *</label>
              <input type="number" step="0.01" min="0.01" required className="agri-input" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Date *</label>
              <input type="date" required className="agri-input" value={form.transaction_date} onChange={(e) => setForm({ ...form, transaction_date: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Farm</label>
              <select className="agri-input" value={form.farm} onChange={(e) => setForm({ ...form, farm: e.target.value })}>
                <option value="">General</option>
                {farms.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </select>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="agri-btn-secondary">Cancel</button>
            <button type="submit" className="agri-btn-primary">Save Transaction</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
