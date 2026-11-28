import { money } from '../format'
import type { Profile } from '../types'

export function TopBar({
  profile,
  onProfile,
  onRating,
}: {
  profile: Profile
  onProfile: () => void
  onRating: () => void
}) {
  return (
    <header className="sticky top-0 z-20 border-b border-white/[0.06] bg-ink-950/85 px-4 pb-3 pt-[max(12px,env(safe-area-inset-top))] backdrop-blur-xl">
      <div className="mx-auto flex max-w-lg items-center gap-3">
        <div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-gradient-to-br from-brand-500 to-indigo-700 text-lg shadow-glow">
          🏢
        </div>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-sm font-black tracking-wide text-white">BUSINESS TYCOON</h1>
          <p className="truncate text-[11px] text-slate-400">
            {profile.level}-daraja · {profile.level_title}
          </p>
        </div>
        <button
          onClick={onRating}
          className="grid h-9 w-9 place-items-center rounded-xl bg-white/5 text-base active:scale-95"
          title="Reyting"
        >
          🏆
        </button>
        <div className="rounded-xl bg-emerald-400/10 px-3 py-1.5 text-right">
          <div className="text-[9px] uppercase tracking-wide text-emerald-300/70">Balans</div>
          <div className="text-sm font-black text-emerald-300">{money(profile.balance)} VD</div>
        </div>
        <button
          onClick={onProfile}
          className="grid h-9 w-9 shrink-0 place-items-center overflow-hidden rounded-full border border-white/10 bg-brand-600 text-xs font-bold text-white active:scale-95"
        >
          {profile.photo_url ? (
            <img src={profile.photo_url} alt="Profil" className="h-full w-full object-cover" />
          ) : (
            profile.first_name.slice(0, 1).toUpperCase()
          )}
        </button>
      </div>
    </header>
  )
}
