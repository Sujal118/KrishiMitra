import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import * as apiClient from '../../api/client.ts'
import { AuthProvider } from './AuthContext.tsx'
import { LoginScreen } from './LoginScreen.tsx'

describe('LoginScreen', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('validates 10-digit phone number and transitions to OTP step', async () => {
    const requestOtpSpy = vi
      .spyOn(apiClient, 'requestOtp')
      .mockResolvedValue({ expires_in: 300 })

    render(
      <AuthProvider>
        <LoginScreen
          onLoginSuccess={vi.fn()}
          onNeedsSignup={vi.fn()}
          onToast={vi.fn()}
        />
      </AuthProvider>,
    )

    const phoneInput = screen.getByLabelText(/mobile number/i)
    const sendButton = screen.getByRole('button', { name: /send otp/i })

    fireEvent.change(phoneInput, { target: { value: '12345' } })
    fireEvent.click(sendButton)
    expect(await screen.findByRole('alert')).toHaveTextContent(
      /valid 10-digit mobile number/i,
    )
    expect(requestOtpSpy).not.toHaveBeenCalled()

    fireEvent.change(phoneInput, { target: { value: '9876543210' } })
    fireEvent.click(sendButton)

    await waitFor(() => {
      expect(requestOtpSpy).toHaveBeenCalledWith('+919876543210')
    })
    expect(await screen.findByLabelText(/6-digit otp/i)).toBeInTheDocument()
  })
})
