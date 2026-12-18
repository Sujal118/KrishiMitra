const API_BASE_URL = (
  import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'
).replace(/\/+$/, '')

export class ApiError extends Error {
  status: number
  code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

export interface OtpRequestResponse {
  expires_in: number
}

export type OtpVerifyResponse =
  | { access_token: string; is_new: false }
  | { signup_token: string; is_new: true }

export type UserRole = 'farmer' | 'buyer'

export interface RegisterPayload {
  signup_token: string
  name: string
  role: UserRole
  state: string
  district: string
  locality: string
  email?: string
  farm_name?: string
  buyer_type?: string
  business_address?: string
  gst_number?: string
}

export interface UserProfile {
  id: string
  phone: string
  name: string
  email: string | null
  role: UserRole
  state: string
  district: string
  locality: string
  farm_name: string | null
  buyer_type: string | null
  business_address: string | null
  gst_number: string | null
}

export interface UpdateProfilePayload {
  name?: string
  email?: string | null
  state?: string
  district?: string
  locality?: string
  farm_name?: string | null
  buyer_type?: string
  business_address?: string | null
  gst_number?: string | null
}

async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
  accessToken?: string | null,
): Promise<T> {
  const headers = new Headers(options.headers)
  if (!headers.has('Content-Type') && options.body) {
    headers.set('Content-Type', 'application/json')
  }
  if (accessToken) {
    headers.set('Authorization', `Bearer ${accessToken}`)
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  })

  if (!response.ok) {
    let code = 'SERVER_ERROR'
    let message = 'Something went wrong. Please try again.'
    try {
      const body = (await response.json()) as {
        error?: { code?: string; message?: string }
      }
      if (body.error?.code) code = body.error.code
      if (body.error?.message) message = body.error.message
    } catch {
      // Keep fallback message when body is not JSON.
    }
    throw new ApiError(response.status, code, message)
  }

  return (await response.json()) as T
}

export function requestOtp(phone: string): Promise<OtpRequestResponse> {
  return apiFetch<OtpRequestResponse>('/auth/otp/request', {
    method: 'POST',
    body: JSON.stringify({ phone }),
  })
}

export function verifyOtp(
  phone: string,
  code: string,
): Promise<OtpVerifyResponse> {
  return apiFetch<OtpVerifyResponse>('/auth/otp/verify', {
    method: 'POST',
    body: JSON.stringify({ phone, code }),
  })
}

export function registerUser(
  payload: RegisterPayload,
): Promise<{ access_token: string }> {
  return apiFetch<{ access_token: string }>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function getMe(accessToken: string): Promise<UserProfile> {
  return apiFetch<UserProfile>('/me', { method: 'GET' }, accessToken)
}

export function updateMe(
  accessToken: string,
  payload: UpdateProfilePayload,
): Promise<UserProfile> {
  return apiFetch<UserProfile>(
    '/me',
    {
      method: 'PATCH',
      body: JSON.stringify(payload),
    },
    accessToken,
  )
}
