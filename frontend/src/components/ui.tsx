import type { ReactNode } from 'react'

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return (
    <div className={`rounded-2xl border border-white/[0.06] bg-ink-800/80 p-4 shadow-card backdrop-blur-sm ${className}`}>
      {children}
    </div>
  )
}

export function SectionTitle({
  title,
  subtitle,
  action,
}: {
  title: string
  subtitle?: string
  action?: ReactNode
}) {
  return (
    <div className="mb-3 flex items-end justify-between gap-3">
      <div>
        <h2 className="text-base font-bold text-white">{title}</h2>
        {subtitle && <p className="mt-0.5 text-xs text-slate-400">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

export function Progress({ value, max }: { value: number; max: number }) {
  const percent = max > 0 ? Math.min(100, Math.round((value / max) * 100)) : 0
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
      <div
        className="h-full rounded-full bg-gradient-to-r from-brand-500 to-emerald-400 transition-all duration-500"
        style={{ width: `${percent}%` }}
      />
    </div>
  )
}

export function StatBox({
  icon,
  label,
  value,
  color = 'text-white',
}: {
  icon: string
  label: string
  value: string
  color?: string
}) {
  return (
    <div className="rounded-xl bg-white/[0.04] p-3">
      <div className="text-lg leading-none">{icon}</div>
      <div className={`mt-2 text-sm font-bold ${color}`}>{value}</div>
      <div className="mt-0.5 text-[10px] uppercase tracking-wide text-slate-500">{label}</div>
    </div>
  )
}

export function Empty({ emoji, text }: { emoji: string; text: string }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-white/10 py-8 text-center">
      <span className="text-3xl">{emoji}</span>
      <p className="mt-2 text-sm text-slate-400">{text}</p>
    </div>
  )
}

export function Button({
  children,
  onClick,
  disabled,
  variant = 'primary',
  className = '',
  type = 'button',
}: {
  children: ReactNode
  onClick?: () => void
  disabled?: boolean
  variant?: 'primary' | 'ghost' | 'danger' | 'success'
  className?: string
  type?: 'button' | 'submit'
}) {
  const variants: Record<string, string> = {
    primary: 'bg-brand-600 hover:bg-brand-500 text-white',
    ghost: 'bg-white/5 hover:bg-white/10 text-slate-200 border border-white/10',
    danger: 'bg-rose-500/15 hover:bg-rose-500/25 text-rose-300 border border-rose-400/20',
    success: 'bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300 border border-emerald-400/20',
  }
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`rounded-xl px-4 py-2.5 text-sm font-semibold transition active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-40 ${variants[variant]} ${className}`}
    >
      {children}
    </button>
  )
}

export function LoadingScreen() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-ink-950">
      <div className="animate-pulse text-5xl">🏢</div>
      <div className="text-lg font-black tracking-wide text-white">BUSINESS TYCOON</div>
      <div className="h-1 w-32 overflow-hidden rounded-full bg-white/10">
        <div className="h-full w-1/2 animate-pulse rounded-full bg-brand-500" />
      </div>
      <p className="text-xs text-slate-500">Imperiyangiz tayyorlanmoqda...</p>
    </div>
  )
}
