import { money } from '../format'
import { Card, Empty, SectionTitle, StatBox } from '../components/ui'
import type { PageProps } from '../types'

export function Rating({ state }: PageProps) {
  const { profile, leaderboard } = state
  const medals = ['🥇', '🥈', '🥉']

  return (
    <div className="space-y-4">
      <Card className="bg-gradient-to-br from-amber-500/20 to-ink-800">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-400">Sizning o‘rningiz</p>
            <p className="mt-1 text-3xl font-black text-white">#{profile.rank ?? '—'}</p>
            <p className="mt-1 text-[11px] text-slate-400">
              {money(profile.balance)} VD · {profile.level}-daraja
            </p>
          </div>
          <span className="text-5xl">🏆</span>
        </div>
      </Card>

      <div className="grid grid-cols-3 gap-3">
        <StatBox icon="💰" label="Jami tushum" value={money(profile.total_earned)} color="text-emerald-300" />
        <StatBox icon="🛒" label="Sotuvlar" value={String(profile.total_sales)} />
        <StatBox icon="⭐" label="Tajriba" value={String(profile.total_xp)} color="text-amber-300" />
      </div>

      <section>
        <SectionTitle title="Eng boy tadbirkorlar" subtitle="Balans bo‘yicha real vaqt reytingi" />
        {leaderboard.length === 0 ? (
          <Empty emoji="🏅" text="Reyting hali shakllanmadi" />
        ) : (
          <Card className="!p-2">
            <div className="space-y-1">
              {leaderboard.map((row) => (
                <div
                  key={row.telegram_id}
                  className={`flex items-center gap-3 rounded-xl px-3 py-2.5 ${
                    row.is_me ? 'bg-brand-500/20 ring-1 ring-brand-400/30' : 'bg-white/[0.02]'
                  }`}
                >
                  <span className="w-7 text-center text-lg">{medals[row.rank - 1] ?? row.rank}</span>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-bold text-white">
                      {row.name} {row.is_me && <span className="text-[10px] text-brand-300">(siz)</span>}
                    </p>
                    <p className="text-[10px] text-slate-500">
                      {row.username ? `@${row.username}` : 'foydalanuvchi'} · {row.level}-daraja
                    </p>
                  </div>
                  <span className="text-sm font-black text-emerald-300">{money(row.balance)} VD</span>
                </div>
              ))}
            </div>
          </Card>
        )}
      </section>

      <p className="pb-2 text-center text-[10px] text-slate-600">
        Reyting har bir daromad o‘zgarishida avtomatik yangilanadi.
      </p>
    </div>
  )
}
