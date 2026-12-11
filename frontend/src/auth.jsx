import { createContext, useContext, useEffect, useState } from 'react'
import { api, clearToken, getToken, saveToken } from './api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isReady, setIsReady] = useState(!getToken())

  useEffect(() => {
    const onLoggedOut = () => setUser(null)
    window.addEventListener('resumate:loggedOut', onLoggedOut)
    if (getToken()) {
      api.get('/auth/me').then(setUser).catch(() => {}).finally(() => setIsReady(true))
    }
    return () => window.removeEventListener('resumate:loggedOut', onLoggedOut)
  }, [])

  const authenticate = async (path, body) => {
    const data = await api.post(path, body)
    saveToken(data.token)
    setUser(data.user)
  }

  const value = {
    user,
    isReady,
    login: (body) => authenticate('/auth/login', body),
    signup: (body) => authenticate('/auth/signup', body),
    logout: () => {
      clearToken()
      setUser(null)
    },
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
