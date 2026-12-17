import React, { useState } from 'react'
import { Lock, UserCheck } from 'lucide-react'
import { useAuth } from '../hooks/useAuth'
import api, { extractApiError } from '../services/api'
import { AlertBanner, PageHeader } from '../components/UI'

export default function ProfilePage() {
  const { user, refreshProfile } = useAuth()
  const [profileForm, setProfileForm] = useState({
    first_name: user?.first_name || '',
    last_name: user?.last_name || '',
    email: user?.email || '',
    phone_number: user?.phone_number || '',
    location: user?.location || '',
    preferred_language: user?.preferred_language || 'en',
    bio: user?.bio || '',
  })
  const [pwForm, setPwForm] = useState({
    old_password: '',
    new_password: '',
    new_password_confirm: '',
  })
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')

  const handleProfileSave = async (e) => {
    e.preventDefault()
    setMsg('')
    setErr('')
    try {
      await api.patch('/auth/profile/', profileForm)
      await refreshProfile()
      setMsg('Profile updated successfully.')
    } catch (error) {
      setErr(extractApiError(error))
    }
  }

  const handlePasswordChange = async (e) => {
    e.preventDefault()
    setMsg('')
    setErr('')
    try {
      await api.post('/auth/change-password/', pwForm)
      setPwForm({ old_password: '', new_password: '', new_password_confirm: '' })
      setMsg('Password changed successfully.')
    } catch (error) {
      setErr(extractApiError(error))
    }
  }

  return (
    <div>
      <PageHeader title="User Profile & Password Security" subtitle="Manage your account information, language preference, and password." />
      <AlertBanner type="success" message={msg} onClose={() => setMsg('')} />
      <AlertBanner type="error" message={err} onClose={() => setErr('')} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={handleProfileSave} className="agri-card p-6 space-y-4">
          <h2 className="font-bold text-slate-900 flex items-center gap-2">
            <UserCheck className="h-5 w-5 text-agri-600" /> Account Details ({user?.username} • {user?.role})
          </h2>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">First Name</label>
              <input className="agri-input" value={profileForm.first_name} onChange={(e) => setProfileForm({ ...profileForm, first_name: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Last Name</label>
              <input className="agri-input" value={profileForm.last_name} onChange={(e) => setProfileForm({ ...profileForm, last_name: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Email</label>
              <input type="email" className="agri-input" value={profileForm.email} onChange={(e) => setProfileForm({ ...profileForm, email: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Phone</label>
              <input className="agri-input" value={profileForm.phone_number} onChange={(e) => setProfileForm({ ...profileForm, phone_number: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Default Location</label>
              <input className="agri-input" value={profileForm.location} onChange={(e) => setProfileForm({ ...profileForm, location: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Assistant Language</label>
              <select className="agri-input" value={profileForm.preferred_language} onChange={(e) => setProfileForm({ ...profileForm, preferred_language: e.target.value })}>
                <option value="en">English</option>
                <option value="te">Telugu (తెలుగు)</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Bio / Notes</label>
            <textarea rows={2} className="agri-input" value={profileForm.bio} onChange={(e) => setProfileForm({ ...profileForm, bio: e.target.value })} />
          </div>
          <button type="submit" className="agri-btn-primary">Save Profile</button>
        </form>

        <form onSubmit={handlePasswordChange} className="agri-card p-6 space-y-4 h-fit">
          <h2 className="font-bold text-slate-900 flex items-center gap-2">
            <Lock className="h-5 w-5 text-agri-600" /> Password Management
          </h2>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Current Password</label>
            <input type="password" required className="agri-input" value={pwForm.old_password} onChange={(e) => setPwForm({ ...pwForm, old_password: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">New Password</label>
            <input type="password" required minLength={8} className="agri-input" value={pwForm.new_password} onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Confirm New Password</label>
            <input type="password" required minLength={8} className="agri-input" value={pwForm.new_password_confirm} onChange={(e) => setPwForm({ ...pwForm, new_password_confirm: e.target.value })} />
          </div>
          <button type="submit" className="agri-btn-primary">Update Password</button>
        </form>
      </div>
    </div>
  )
}
