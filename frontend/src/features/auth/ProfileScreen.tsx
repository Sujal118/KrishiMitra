import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'
import {
  ApiError,
  getMe,
  updateMe,
  type UpdateProfilePayload,
  type UserProfile,
} from '../../api/client.ts'
import type { ToastVariant } from '../../components/Toast.tsx'
import { useAuth } from './authContext.ts'

interface ProfileScreenProps {
  onLogout: () => void
  onToast: (variant: ToastVariant, message: string) => void
}

export function ProfileScreen({ onLogout, onToast }: ProfileScreenProps) {
  const { accessToken, clearSession } = useAuth()
  const queryClient = useQueryClient()
  const [isEditing, setIsEditing] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)

  const profileQuery = useQuery({
    queryKey: ['me', accessToken],
    queryFn: () => getMe(accessToken ?? ''),
    enabled: Boolean(accessToken),
  })

  const [name, setName] = useState('')
  const [stateName, setStateName] = useState('')
  const [district, setDistrict] = useState('')
  const [locality, setLocality] = useState('')
  const [farmName, setFarmName] = useState('')
  const [buyerType, setBuyerType] = useState('')

  const updateMutation = useMutation({
    mutationFn: (payload: UpdateProfilePayload) =>
      updateMe(accessToken ?? '', payload),
    onSuccess: (updated) => {
      queryClient.setQueryData(['me', accessToken], updated)
      setIsEditing(false)
      setFormError(null)
      onToast('success', 'Profile updated.')
    },
    onError: (err) => {
      const msg =
        err instanceof ApiError ? err.message : 'Unable to update profile.'
      setFormError(msg)
      onToast('error', msg)
    },
  })

  function startEditing(profile: UserProfile) {
    setName(profile.name)
    setStateName(profile.state)
    setDistrict(profile.district)
    setLocality(profile.locality)
    setFarmName(profile.farm_name ?? '')
    setBuyerType(profile.buyer_type ?? '')
    setFormError(null)
    setIsEditing(true)
  }

  function handleSave(event: FormEvent, profile: UserProfile) {
    event.preventDefault()
    setFormError(null)
    if (!name.trim() || !stateName.trim() || !district.trim() || !locality.trim()) {
      setFormError('Required fields cannot be empty.')
      return
    }
    if (profile.role === 'buyer' && !buyerType.trim()) {
      setFormError('Buyer type cannot be empty.')
      return
    }

    updateMutation.mutate({
      name: name.trim(),
      state: stateName.trim(),
      district: district.trim(),
      locality: locality.trim(),
      ...(profile.role === 'farmer'
        ? { farm_name: farmName.trim() || null }
        : { buyer_type: buyerType.trim() }),
    })
  }

  if (profileQuery.isLoading) {
    return (
      <section className="w-full max-w-md bg-surface border border-border rounded-card shadow-card p-6 text-center">
        <p className="text-[16px]">Loading profile...</p>
      </section>
    )
  }

  if (profileQuery.isError || !profileQuery.data) {
    return (
      <section className="w-full max-w-md bg-surface border border-border rounded-card shadow-card p-6 space-y-4 text-center">
        <p className="text-[14px] text-error font-semibold">
          {profileQuery.error instanceof ApiError
            ? profileQuery.error.message
            : 'Unable to load profile.'}
        </p>
        <button
          type="button"
          onClick={() => void profileQuery.refetch()}
          className="min-h-[44px] px-4 rounded-input bg-primary text-on-primary text-[16px] font-semibold cursor-pointer"
        >
          Retry
        </button>
      </section>
    )
  }

  const profile = profileQuery.data

  return (
    <section
      aria-label="Profile"
      className="w-full max-w-md bg-surface border border-border rounded-card shadow-card p-6 space-y-6"
    >
      <header className="flex items-start justify-between gap-3">
        <div>
          <h1 className="text-[24px] font-bold">{profile.name}</h1>
          <p className="text-[14px]">{profile.phone}</p>
        </div>
        <span className="inline-flex items-center px-3 py-1 rounded-pill border border-primary text-primary text-[12px] font-semibold capitalize">
          {profile.role}
        </span>
      </header>

      {isEditing ? (
        <form
          onSubmit={(e) => handleSave(e, profile)}
          className="space-y-4"
          noValidate
        >
          <div className="space-y-2">
            <label htmlFor="edit-name" className="block text-[14px] font-semibold">
              Full name
            </label>
            <input
              id="edit-name"
              type="text"
              value={name}
              disabled={updateMutation.isPending}
              onChange={(e) => setName(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px]"
            />
          </div>
          <div className="space-y-2">
            <label htmlFor="edit-state" className="block text-[14px] font-semibold">
              State
            </label>
            <input
              id="edit-state"
              type="text"
              value={stateName}
              disabled={updateMutation.isPending}
              onChange={(e) => setStateName(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px]"
            />
          </div>
          <div className="space-y-2">
            <label htmlFor="edit-district" className="block text-[14px] font-semibold">
              District
            </label>
            <input
              id="edit-district"
              type="text"
              value={district}
              disabled={updateMutation.isPending}
              onChange={(e) => setDistrict(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px]"
            />
          </div>
          <div className="space-y-2">
            <label htmlFor="edit-locality" className="block text-[14px] font-semibold">
              Locality
            </label>
            <input
              id="edit-locality"
              type="text"
              value={locality}
              disabled={updateMutation.isPending}
              onChange={(e) => setLocality(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px]"
            />
          </div>
          {profile.role === 'farmer' ? (
            <div className="space-y-2">
              <label htmlFor="edit-farm" className="block text-[14px] font-semibold">
                Farm name (optional)
              </label>
              <input
                id="edit-farm"
                type="text"
                value={farmName}
                disabled={updateMutation.isPending}
                onChange={(e) => setFarmName(e.target.value)}
                className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px]"
              />
            </div>
          ) : (
            <div className="space-y-2">
              <label htmlFor="edit-buyer-type" className="block text-[14px] font-semibold">
                Buyer type
              </label>
              <input
                id="edit-buyer-type"
                type="text"
                value={buyerType}
                disabled={updateMutation.isPending}
                onChange={(e) => setBuyerType(e.target.value)}
                className="w-full min-h-[44px] px-3 rounded-input border border-border bg-surface text-[16px]"
              />
            </div>
          )}

          {formError ? (
            <p role="alert" className="text-[14px] text-error font-semibold">
              {formError}
            </p>
          ) : null}

          <div className="flex gap-3">
            <button
              type="submit"
              disabled={updateMutation.isPending}
              className="flex-1 min-h-[44px] px-4 rounded-input bg-primary text-on-primary text-[16px] font-semibold cursor-pointer disabled:opacity-50"
            >
              {updateMutation.isPending ? 'Saving...' : 'Save changes'}
            </button>
            <button
              type="button"
              disabled={updateMutation.isPending}
              onClick={() => setIsEditing(false)}
              className="min-h-[44px] px-4 rounded-input border border-border text-[16px] font-semibold cursor-pointer disabled:opacity-50"
            >
              Cancel
            </button>
          </div>
        </form>
      ) : (
        <div className="space-y-4">
          <dl className="space-y-2 text-[14px]">
            <div className="flex justify-between gap-2">
              <dt className="font-semibold">Location</dt>
              <dd className="text-right">
                {profile.locality}, {profile.district}, {profile.state}
              </dd>
            </div>
            {profile.role === 'farmer' ? (
              <div className="flex justify-between gap-2">
                <dt className="font-semibold">Farm name</dt>
                <dd>{profile.farm_name || '—'}</dd>
              </div>
            ) : (
              <div className="flex justify-between gap-2">
                <dt className="font-semibold">Buyer type</dt>
                <dd>{profile.buyer_type || '—'}</dd>
              </div>
            )}
          </dl>

          <button
            type="button"
            onClick={() => startEditing(profile)}
            className="w-full min-h-[44px] px-4 rounded-input bg-primary text-on-primary text-[16px] font-semibold cursor-pointer"
          >
            Edit profile
          </button>

          <button
            type="button"
            onClick={() => {
              clearSession()
              queryClient.removeQueries({ queryKey: ['me'] })
              onLogout()
            }}
            className="w-full min-h-[44px] px-4 rounded-input border border-border text-[16px] font-semibold cursor-pointer"
          >
            Log out
          </button>
        </div>
      )}
    </section>
  )
}
