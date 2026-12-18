import { useCallback, useMemo, useState, type ReactNode } from 'react'
import { AuthContext } from './authContext.ts'

export function AuthProvider({ children }: { children: ReactNode }) {
  // Tokens stay strictly in React memory (never localStorage or sessionStorage).
  const [accessToken, setAccessTokenState] = useState<string | null>(null)
  const [signupToken, setSignupToken] = useState<string | null>(null)
  const [pendingPhone, setPendingPhone] = useState<string | null>(null)

  const setAccessToken = useCallback((token: string) => {
    setAccessTokenState(token)
    setSignupToken(null)
    setPendingPhone(null)
  }, [])

  const setSignupSession = useCallback((token: string, phone: string) => {
    setAccessTokenState(null)
    setSignupToken(token)
    setPendingPhone(phone)
  }, [])

  const clearSession = useCallback(() => {
    setAccessTokenState(null)
    setSignupToken(null)
    setPendingPhone(null)
  }, [])

  const value = useMemo(
    () => ({
      accessToken,
      signupToken,
      pendingPhone,
      isAuthenticated: accessToken !== null,
      setAccessToken,
      setSignupSession,
      clearSession,
    }),
    [accessToken, signupToken, pendingPhone, setAccessToken, setSignupSession, clearSession],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
