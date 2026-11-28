export interface ToastMessage {
  message: string
  kind: 'ok' | 'error'
}

export function Toast({ toast, onClose }: { toast: ToastMessage | null; onClose: () => void }) {
  if (!toast) return null
  return (
    <button
      onClick={onClose}
      className={`fixed left-1/2 top-20 z-50 w-[calc(100%-2rem)] max-w-md -translate-x-1/2 animate-pop rounded-xl border px-4 py-3 text-left text-sm font-semibold shadow-card backdrop-blur-xl ${
        toast.kind === 'ok'
          ? 'border-emerald-400/30 bg-emerald-950/90 text-emerald-200'
          : 'border-rose-400/30 bg-rose-950/90 text-rose-200'
      }`}
    >
      {toast.kind === 'ok' ? '✅ ' : '⚠️ '}
      {toast.message}
    </button>
  )
}
