import React from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './hooks/useAuth'
import { LoadingSpinner } from './components/UI'
import DashboardLayout from './layouts/DashboardLayout'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import FarmsPage from './pages/FarmsPage'
import CropsPage from './pages/CropsPage'
import SoilPage from './pages/SoilPage'
import CropRecommendationPage from './pages/CropRecommendationPage'
import DiseaseDetectionPage from './pages/DiseaseDetectionPage'
import AssistantPage from './pages/AssistantPage'
import KnowledgeBasePage from './pages/KnowledgeBasePage'
import WeatherPage from './pages/WeatherPage'
import IrrigationPage from './pages/IrrigationPage'
import MarketPricesPage from './pages/MarketPricesPage'
import FinancePage from './pages/FinancePage'
import ProfilePage from './pages/ProfilePage'
import AdminPage from './pages/AdminPage'

function ProtectedRoute({ children, adminOnly = false }) {
  const { user, loading } = useAuth()
  if (loading) return <LoadingSpinner label="Verifying session..." />
  if (!user) return <Navigate to="/login" replace />
  if (adminOnly && user.role !== 'admin') return <Navigate to="/dashboard" replace />
  return children
}

export default function App() {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <LoadingSpinner label="Loading AgriSmart AI..." />
      </div>
    )
  }

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/dashboard" replace /> : <LoginPage />} />
      <Route path="/register" element={user ? <Navigate to="/dashboard" replace /> : <RegisterPage />} />

      <Route
        element={
          <ProtectedRoute>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/farms" element={<FarmsPage />} />
        <Route path="/crops" element={<CropsPage />} />
        <Route path="/soil" element={<SoilPage />} />
        <Route path="/recommendations" element={<CropRecommendationPage />} />
        <Route path="/disease-detection" element={<DiseaseDetectionPage />} />
        <Route path="/assistant" element={<AssistantPage />} />
        <Route path="/knowledge-base" element={<KnowledgeBasePage />} />
        <Route path="/weather" element={<WeatherPage />} />
        <Route path="/irrigation" element={<IrrigationPage />} />
        <Route path="/market-prices" element={<MarketPricesPage />} />
        <Route path="/finance" element={<FinancePage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route
          path="/admin"
          element={
            <ProtectedRoute adminOnly>
              <AdminPage />
            </ProtectedRoute>
          }
        />
      </Route>

      <Route path="*" element={<Navigate to={user ? '/dashboard' : '/login'} replace />} />
    </Routes>
  )
}
