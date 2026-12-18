import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import App from './App.tsx'
import { AuthProvider } from './features/auth/AuthContext.tsx'

describe('App', () => {
  it('redirects unauthenticated users to the login screen', () => {
    window.history.replaceState({}, '', '/profile')
    const queryClient = new QueryClient()
    render(
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <App />
        </AuthProvider>
      </QueryClientProvider>,
    )

    expect(
      screen.getByRole('heading', { name: /krishimitra login/i }),
    ).toBeInTheDocument()
    expect(window.location.pathname).toBe('/login')
  })
})
