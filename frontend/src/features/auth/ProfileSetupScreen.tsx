import { useState, type FormEvent } from 'react'
import { ApiError, registerUser, type UserRole } from '../../api/client.ts'
import type { ToastVariant } from '../../components/Toast.tsx'
import { useAuth } from './authContext.ts'

interface ProfileSetupScreenProps {
  onComplete: () => void
  onCancel: () => void
  onToast: (variant: ToastVariant, message: string) => void
}

export function ProfileSetupScreen({
  onComplete,
  onCancel,
  onToast,
}: ProfileSetupScreenProps) {
  const { signupToken, pendingPhone, setAccessToken } = useAuth()
  const [name, setName] = useState('')
  const [role, setRole] = useState<UserRole>('farmer')
  const [stateName, setStateName] = useState('')
  const [district, setDistrict] = useState('')
  const [locality, setLocality] = useState('')
  const [farmName, setFarmName] = useState('')
  const [buyerType, setBuyerType] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError(null)

    if (!signupToken) {
      setError('Signup session expired. Please verify your mobile again.')
      return
    }
    if (!name.trim() || !stateName.trim() || !district.trim() || !locality.trim()) {
      setError('Please fill all required fields.')
      return
    }
    if (role === 'buyer' && !buyerType.trim()) {
      setError('Buyer type is required for buyer accounts.')
      return
    }

    setIsLoading(true)
    try {
      const result = await registerUser({
        signup_token: signupToken,
        name: name.trim(),
        role,
        state: stateName.trim(),
        district: district.trim(),
        locality: locality.trim(),
        farm_name: role === 'farmer' ? farmName.trim() || undefined : undefined,
        buyer_type: role === 'buyer' ? buyerType.trim() : undefined,
      })
      setAccessToken(result.access_token)
      onToast('success', 'Profile created successfully.')
      onComplete()
    } catch (err) {
      const msg =
        err instanceof ApiError ? err.message : 'Unable to create profile.'
      setError(msg)
      onToast('error', msg)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <section
      aria-label="Profile setup"
      className="w-full max-w-md bg-surface border border-border rounded-card shadow-card p-6 space-y-6"
    >
      <header className="space-y-1 text-center">
        <h1 className="text-[24px] font-bold">Set up your profile</h1>
        {pendingPhone ? (
          <p className="text-[14px]">Verified mobile: {pendingPhone}</p>
        ) : null}
      </header>

      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <div className="space-y-2">
          <label htmlFor="setup-name" className="block text-[14px] font-semibold">
            Full name
          </label>
          <input
            id="setup-name"
            type="text"
            value={name}
            disabled={isLoading}
            onChange={(e) => setName(e.target.value)}
            className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50"
          />
        </div>

        <fieldset className="space-y-2">
          <legend className="text-[14px] font-semibold">Account role</legend>
          <div className="grid grid-cols-2 gap-3">
            {(['farmer', 'buyer'] as const).map((option) => (
              <button
                key={option}
                type="button"
                disabled={isLoading}
                onClick={() => setRole(option)}
                className={`min-h-[44px] px-4 rounded-input border text-[16px] font-semibold capitalize cursor-pointer disabled:opacity-50 ${
                  role === option
                    ? 'bg-primary text-on-primary border-primary'
                    : 'bg-surface text-text border-border'
                }`}
              >
                {option}
              </button>
            ))}
          </div>
        </fieldset>

        <div className="space-y-2">
          <label htmlFor="setup-state" className="block text-[14px] font-semibold">
            State
          </label>
          <input
            id="setup-state"
            type="text"
            value={stateName}
            disabled={isLoading}
            onChange={(e) => setStateName(e.target.value)}
            className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50"
          />
        </div>

        <div className="space-y-2">
          <label htmlFor="setup-district" className="block text-[14px] font-semibold">
            District
          </label>
          <input
            id="setup-district"
            type="text"
            value={district}
            disabled={isLoading}
            onChange={(e) => setDistrict(e.target.value)}
            className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50"
          />
        </div>

        <div className="space-y-2">
          <label htmlFor="setup-locality" className="block text-[14px] font-semibold">
            Locality / Village / Area
          </label>
          <input
            id="setup-locality"
            type="text"
            value={locality}
            disabled={isLoading}
            onChange={(e) => setLocality(e.target.value)}
            className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50"
          />
        </div>

        {role === 'farmer' ? (
          <div className="space-y-2">
            <label htmlFor="setup-farm" className="block text-[14px] font-semibold">
              Farm name (optional)
            </label>
            <input
              id="setup-farm"
              type="text"
              value={farmName}
              disabled={isLoading}
              onChange={(e) => setFarmName(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50"
            />
          </div>
        ) : (
          <div className="space-y-2">
            <label htmlFor="setup-buyer-type" className="block text-[14px] font-semibold">
              Buyer type
            </label>
            <input
              id="setup-buyer-type"
              type="text"
              placeholder="e.g. wholesaler, retailer, processor"
              value={buyerType}
              disabled={isLoading}
              onChange={(e) => setBuyerType(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-50"
            />
          </div>
        )}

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
          {isLoading ? 'Creating profile...' : 'Complete setup'}
        </button>

        <button
          type="button"
          disabled={isLoading}
          onClick={onCancel}
          className="w-full min-h-[44px] px-4 rounded-input border border-border text-[16px] font-semibold cursor-pointer disabled:opacity-50"
        >
          Back to login
        </button>
      </form>
    </section>
  )
}
