import { createContext, useContext } from 'react'

export interface AuthContextValue {
  accessToken: string | null
  signupToken: string | null
  pendingPhone: string | null
  isAuthenticated: boolean
  setAccessToken: (token: string) => void
  setSignupSession: (token: string, phone: string) => void
  clearSession: () => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return ctx
}
