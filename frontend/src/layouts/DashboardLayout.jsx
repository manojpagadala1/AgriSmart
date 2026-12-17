import React, { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  BookOpen,
  Bot,
  CloudSun,
  Cpu,
  FlaskConical,
  LayoutDashboard,
  Leaf,
  LogOut,
  MapPin,
  Menu,
  Microscope,
  ShieldCheck,
  Sparkles,
  Sprout,
  TrendingUp,
  UserCircle,
  Wallet,
  X,
} from 'lucide-react'
import { useAuth } from '../hooks/useAuth'

const navGroups = [
  {
    label: 'Overview',
    items: [
      { to: '/dashboard', label: 'Farmer Dashboard', icon: LayoutDashboard },
      { to: '/farms', label: 'Farms', icon: MapPin },
      { to: '/crops', label: 'Crops & History', icon: Sprout },
      { to: '/soil', label: 'Soil Health', icon: FlaskConical },
    ],
  },
  {
    label: 'AI Intelligence',
    items: [
      { to: '/assistant', label: 'AI Farming Assistant', icon: Bot },
      { to: '/recommendations', label: 'Crop & Fertilizer AI', icon: Sparkles },
      { to: '/disease-detection', label: 'Leaf Disease Vision', icon: Microscope },
      { to: '/knowledge-base', label: 'RAG Knowledge Base', icon: BookOpen },
    ],
  },
  {
    label: 'Operations & Market',
    items: [
      { to: '/weather', label: 'Live Weather', icon: CloudSun },
      { to: '/irrigation', label: 'Smart IoT Irrigation', icon: Cpu },
      { to: '/market-prices', label: 'Market Prices', icon: TrendingUp },
      { to: '/finance', label: 'Farm Finance', icon: Wallet },
    ],
  },
]

export default function DashboardLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const SidebarContent = () => (
    <div className="flex h-full flex-col bg-white border-r border-slate-200/80">
      <div className="flex items-center justify-between px-5 py-4 border-b border-slate-100">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-agri-600 text-white shadow-sm">
            <Leaf className="h-5 w-5" />
          </div>
          <div>
            <span className="font-display text-lg font-extrabold tracking-tight text-slate-900">
              AgriSmart <span className="text-agri-600">AI</span>
            </span>
            <p className="text-[11px] font-medium text-slate-400">Precision Agronomy SaaS</p>
          </div>
        </div>
        <button
          onClick={() => setSidebarOpen(false)}
          className="lg:hidden rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-6">
        {navGroups.map((group) => (
          <div key={group.label}>
            <p className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">
              {group.label}
            </p>
            <div className="space-y-1">
              {group.items.map((item) => {
                const Icon = item.icon
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    onClick={() => setSidebarOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                        isActive
                          ? 'bg-agri-50 text-agri-800 font-semibold border border-agri-200/70'
                          : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                      }`
                    }
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span className="truncate">{item.label}</span>
                  </NavLink>
                )
              })}
            </div>
          </div>
        ))}

        {user?.role === 'admin' && (
          <div>
            <p className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">
              Administration
            </p>
            <NavLink
              to="/admin"
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? 'bg-agri-50 text-agri-800 font-semibold border border-agri-200/70'
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`
              }
            >
              <ShieldCheck className="h-4 w-4 shrink-0" />
              <span>Admin Console</span>
            </NavLink>
          </div>
        )}
      </nav>

      <div className="border-t border-slate-100 p-3 space-y-1">
        <NavLink
          to="/profile"
          onClick={() => setSidebarOpen(false)}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
              isActive ? 'bg-agri-50 text-agri-800' : 'text-slate-600 hover:bg-slate-50'
            }`
          }
        >
          <UserCircle className="h-4 w-4 shrink-0" />
          <span className="truncate">Profile & Security</span>
        </NavLink>
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-rose-600 hover:bg-rose-50 transition"
        >
          <LogOut className="h-4 w-4 shrink-0" />
          <span>Sign Out</span>
        </button>
      </div>
    </div>
  )

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 sticky top-0 h-screen">
        <SidebarContent />
      </aside>

      {/* Mobile Drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-slate-900/40" onClick={() => setSidebarOpen(false)} />
          <div className="relative w-72 max-w-[85vw] h-full z-10">
            <SidebarContent />
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-200/80 bg-white/90 backdrop-blur px-4 sm:px-6 py-3">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-50"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 text-xs font-medium text-slate-500">
              <span className="inline-block h-2 w-2 rounded-full bg-agri-500" />
              <span>Smart Agriculture Intelligence Workspace</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="text-right hidden sm:block">
              <p className="text-sm font-semibold text-slate-900">
                {user?.first_name || user?.username}
              </p>
              <p className="text-xs text-slate-500 capitalize">
                {user?.role} {user?.location ? `• ${user.location}` : ''}
              </p>
            </div>
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-agri-600 text-sm font-bold text-white uppercase">
              {(user?.first_name?.[0] || user?.username?.[0] || 'A')}
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
