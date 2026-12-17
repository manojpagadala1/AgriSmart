import React, { createContext, useContext, useEffect, useState } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

let inflightProfilePromise = null

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('agrismart_user')
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  })
  const [loading, setLoading] = useState(true)

  const refreshProfile = async () => {
    const token = localStorage.getItem('agrismart_access_token')
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }
    try {
      if (!inflightProfilePromise) {
        inflightProfilePromise = api.get('/auth/profile/').finally(() => {
          inflightProfilePromise = null
        })
      }
      const res = await inflightProfilePromise
      setUser(res.data)
      localStorage.setItem('agrismart_user', JSON.stringify(res.data))
    } catch {
      localStorage.removeItem('agrismart_access_token')
      localStorage.removeItem('agrismart_refresh_token')
      localStorage.removeItem('agrismart_user')
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refreshProfile()
  }, [])

  const login = async (username, password) => {
    const res = await api.post('/auth/login/', { username, password })
    localStorage.setItem('agrismart_access_token', res.data.access)
    localStorage.setItem('agrismart_refresh_token', res.data.refresh)
    localStorage.setItem('agrismart_user', JSON.stringify(res.data.user))
    setUser(res.data.user)
    return res.data.user
  }

  const register = async (payload) => {
    const res = await api.post('/auth/register/', payload)
    localStorage.setItem('agrismart_access_token', res.data.access)
    localStorage.setItem('agrismart_refresh_token', res.data.refresh)
    localStorage.setItem('agrismart_user', JSON.stringify(res.data.user))
    setUser(res.data.user)
    return res.data.user
  }

  const logout = async () => {
    const refresh = localStorage.getItem('agrismart_refresh_token')
    try {
      if (refresh) {
        await api.post('/auth/logout/', { refresh })
      }
    } catch {
      // Clear local session regardless of blacklist response
    } finally {
      localStorage.removeItem('agrismart_access_token')
      localStorage.removeItem('agrismart_refresh_token')
      localStorage.removeItem('agrismart_user')
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshProfile, setUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
