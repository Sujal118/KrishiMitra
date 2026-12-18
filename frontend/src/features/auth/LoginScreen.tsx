import { useEffect, useState, type FormEvent } from 'react'
import { ApiError, requestOtp, verifyOtp } from '../../api/client.ts'
import type { ToastVariant } from '../../components/Toast.tsx'
import { useAuth } from './authContext.ts'

interface LoginScreenProps {
  onLoginSuccess: () => void
  onNeedsSignup: () => void
  onToast: (variant: ToastVariant, message: string) => void
}

const RESEND_SECONDS = 30

export function LoginScreen({
  onLoginSuccess,
  onNeedsSignup,
  onToast,
}: LoginScreenProps) {
  const { setAccessToken, setSignupSession } = useAuth()
  const [step, setStep] = useState<'phone' | 'otp'>('phone')
  const [digits, setDigits] = useState('')
  const [otp, setOtp] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [resendIn, setResendIn] = useState(0)

  const fullPhone = `+91${digits}`

  useEffect(() => {
    if (step !== 'otp' || resendIn <= 0) return
    const timer = window.setInterval(() => {
      setResendIn((prev) => (prev > 0 ? prev - 1 : 0))
    }, 1000)
    return () => window.clearInterval(timer)
  }, [step, resendIn])

  async function handleRequestOtp(event?: FormEvent) {
    event?.preventDefault()
    setError(null)

    if (!/^[0-9]{10}$/.test(digits)) {
      setError('Enter a valid 10-digit mobile number.')
      return
    }

    setIsLoading(true)
    try {
      await requestOtp(fullPhone)
      setStep('otp')
      setOtp('')
      setResendIn(RESEND_SECONDS)
      onToast('success', 'OTP sent. Check your messages.')
    } catch (err) {
      const msg =
        err instanceof ApiError ? err.message : 'Unable to send OTP right now.'
      setError(msg)
      onToast('error', msg)
    } finally {
      setIsLoading(false)
    }
  }

  async function handleVerifyOtp(event: FormEvent) {
    event.preventDefault()
    setError(null)

    if (!/^[0-9]{6}$/.test(otp)) {
      setError('Enter the 6-digit OTP.')
      return
    }

    setIsLoading(true)
    try {
      const result = await verifyOtp(fullPhone, otp)
      if (result.is_new) {
        setSignupSession(result.signup_token, fullPhone)
        onToast('success', 'Mobile verified. Complete your profile.')
        onNeedsSignup()
      } else {
        setAccessToken(result.access_token)
        onToast('success', 'Logged in successfully.')
        onLoginSuccess()
      }
    } catch (err) {
      const msg =
        err instanceof ApiError ? err.message : 'Unable to verify OTP.'
      setError(msg)
      onToast('error', msg)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <section
      aria-label="Login"
      className="w-full max-w-md bg-surface border border-border rounded-card shadow-card p-6 space-y-6"
    >
      <header className="space-y-1 text-center">
        <h1 className="text-[24px] font-bold">KrishiMitra Login</h1>
        <p className="text-[14px]">
          {step === 'phone'
            ? 'Enter your mobile number to receive a 6-digit OTP.'
            : `Enter the 6-digit OTP sent to ${fullPhone}`}
        </p>
      </header>

      {step === 'phone' ? (
        <form onSubmit={handleRequestOtp} className="space-y-4" noValidate>
          <div className="space-y-2">
            <label htmlFor="phone-input" className="block text-[14px] font-semibold">
              Mobile number
            </label>
            <div
              className={`flex items-center rounded-input border bg-surface ${
                error ? 'border-error' : 'border-border'
              } focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-primary`}
            >
              <span className="px-3 text-[16px] font-semibold border-r border-border">
                +91
              </span>
              <input
                id="phone-input"
                type="tel"
                inputMode="numeric"
                maxLength={10}
                value={digits}
                disabled={isLoading}
                onChange={(e) => setDigits(e.target.value.replace(/\D/g, ''))}
                placeholder="9876543210"
                className="w-full min-h-[44px] px-3 bg-transparent text-[16px] outline-none disabled:opacity-50"
              />
            </div>
          </div>

          {error ? (
            <p role="alert" className="text-[14px] text-error font-semibold">
              {error}
            </p>
          ) : null}

          <button
            type="submit"
            disabled={isLoading}
            className="w-full min-h-[44px] px-4 rounded-input bg-primary text-on-primary text-[16px] font-semibold cursor-pointer disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            {isLoading ? 'Sending OTP...' : 'Send OTP'}
          </button>
        </form>
      ) : (
        <form onSubmit={handleVerifyOtp} className="space-y-4" noValidate>
          <div className="space-y-2">
            <label htmlFor="otp-input" className="block text-[14px] font-semibold">
              6-digit OTP
            </label>
            <input
              id="otp-input"
              type="text"
              inputMode="numeric"
              maxLength={6}
              value={otp}
              disabled={isLoading}
              onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
              placeholder="123456"
              className={`w-full min-h-[44px] px-3 rounded-input border bg-surface text-[20px] tracking-[0.25em] text-center ${
                error ? 'border-error' : 'border-border'
              } focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50`}
            />
          </div>

          {error ? (
            <p role="alert" className="text-[14px] text-error font-semibold">
              {error}
            </p>
          ) : null}

          <button
            type="submit"
            disabled={isLoading}
            className="w-full min-h-[44px] px-4 rounded-input bg-primary text-on-primary text-[16px] font-semibold cursor-pointer disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            {isLoading ? 'Verifying...' : 'Verify OTP'}
          </button>

          <div className="flex items-center justify-between gap-2 text-[14px]">
            <button
              type="button"
              disabled={isLoading}
              onClick={() => {
                setStep('phone')
                setError(null)
                setOtp('')
              }}
              className="min-h-[44px] px-2 underline cursor-pointer disabled:opacity-50"
            >
              Change number
            </button>
            <button
              type="button"
              disabled={isLoading || resendIn > 0}
              onClick={() => void handleRequestOtp()}
              className="min-h-[44px] px-2 font-semibold text-primary cursor-pointer disabled:opacity-50"
            >
              {resendIn > 0 ? `Resend OTP in ${resendIn}s` : 'Resend OTP'}
            </button>
          </div>
        </form>
      )}
    </section>
  )
}
