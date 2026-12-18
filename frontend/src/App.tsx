import { useCallback, useEffect, useState } from 'react'
import {
  Toast,
  type ToastMessage,
  type ToastVariant,
} from './components/Toast.tsx'
import { useAuth } from './features/auth/authContext.ts'
import { LoginScreen } from './features/auth/LoginScreen.tsx'
import { ProfileScreen } from './features/auth/ProfileScreen.tsx'
import { ProfileSetupScreen } from './features/auth/ProfileSetupScreen.tsx'

function resolveActivePath(
  path: string,
  isAuthenticated: boolean,
  hasSignupToken: boolean,
): string {
  if (isAuthenticated) {
    return path === '/login' || path === '/register' ? '/profile' : path
  }
  if (path === '/register' && hasSignupToken) {
    return '/register'
  }
  return '/login'
}

function App() {
  const { isAuthenticated, signupToken, clearSession } = useAuth()
  const [path, setPath] = useState(() => window.location.pathname)
  const [toast, setToast] = useState<ToastMessage | null>(null)

  const activePath = resolveActivePath(
    path,
    isAuthenticated,
    Boolean(signupToken),
  )

  const navigate = useCallback((nextPath: string, replace = false) => {
    if (window.location.pathname !== nextPath) {
      if (replace) {
        window.history.replaceState({}, '', nextPath)
      } else {
        window.history.pushState({}, '', nextPath)
      }
    }
    setPath(nextPath)
  }, [])

  const showToast = useCallback((variant: ToastVariant, message: string) => {
    setToast({ id: Date.now(), variant, message })
  }, [])

  useEffect(() => {
    const onPopState = () => setPath(window.location.pathname)
    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  }, [])

  useEffect(() => {
    if (window.location.pathname !== activePath) {
      window.history.replaceState({}, '', activePath)
    }
  }, [activePath])

  return (
    <main className="min-h-screen bg-background text-text flex flex-col items-center justify-center p-6">
      {activePath === '/register' && signupToken ? (
        <ProfileSetupScreen
          onComplete={() => navigate('/profile', true)}
          onCancel={() => {
            clearSession()
            navigate('/login', true)
          }}
          onToast={showToast}
        />
      ) : isAuthenticated && activePath === '/profile' ? (
        <ProfileScreen
          onLogout={() => {
            showToast('success', 'Logged out.')
            navigate('/login', true)
          }}
          onToast={showToast}
        />
      ) : (
        <LoginScreen
          onLoginSuccess={() => navigate('/profile', true)}
          onNeedsSignup={() => navigate('/register', true)}
          onToast={showToast}
        />
      )}

      <Toast toast={toast} onDismiss={() => setToast(null)} />
    </main>
  )
}

export default App
