import { useEffect } from 'react'

export type ToastVariant = 'success' | 'warning' | 'error'

export interface ToastMessage {
  id: number
  variant: ToastVariant
  message: string
}

interface ToastProps {
  toast: ToastMessage | null
  onDismiss: () => void
}

const VARIANT_CLASSES: Record<ToastVariant, string> = {
  success: 'border-success text-success',
  warning: 'border-warning text-warning',
  error: 'border-error text-error',
}

export function Toast({ toast, onDismiss }: ToastProps) {
  useEffect(() => {
    if (!toast || toast.variant === 'error') return
    const timer = window.setTimeout(onDismiss, 4000)
    return () => window.clearTimeout(timer)
  }, [toast, onDismiss])

  if (!toast) return null

  return (
    <div
      role="status"
      aria-live={toast.variant === 'error' ? 'assertive' : 'polite'}
      className={`fixed bottom-4 right-4 left-4 sm:left-auto sm:max-w-sm bg-surface border rounded-card shadow-card p-4 flex items-center justify-between gap-3 ${VARIANT_CLASSES[toast.variant]}`}
    >
      <p className="text-[14px] font-semibold">{toast.message}</p>
      <button
        type="button"
        onClick={onDismiss}
        className="min-h-[44px] min-w-[44px] rounded-input text-[14px] font-semibold text-text cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        aria-label="Close notification"
      >
        ×
      </button>
    </div>
  )
}
