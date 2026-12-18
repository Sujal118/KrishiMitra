import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import App from './App.tsx'

describe('App', () => {
  it('renders the KrishiMitra heading and theme demo', () => {
    const queryClient = new QueryClient()
    render(
      <QueryClientProvider client={queryClient}>
        <App />
      </QueryClientProvider>,
    )

    expect(
      screen.getByRole('heading', { name: /krishimitra/i }),
    ).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: /sell produce/i }),
    ).toBeInTheDocument()
    expect(screen.getByText(/available/i)).toBeInTheDocument()
  })
})
