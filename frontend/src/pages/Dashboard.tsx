import { api } from '../api'
import { money, time } from '../format'
import type { PageProps, Tab } from '../types'
import { BRANCH_TYPES, TRANSACTION_LABELS } from '../gameData'
import { Button, Card, Empty, Progress, SectionTitle, StatBox } from '../components/ui'

export function Dashboard({
  state,
  busy,
  run,
  onNavigate,
}: PageProps & { onNavigate: (tab: Tab) => void }) {
  const { profile, business } = state
  const nextBranch = BRANCH_TYPES.find(
    (item) => item.unlock_level > profile.level && item.key !== 'mall'
  )

  return (
    <div className="space-y-4">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-brand-600 via-indigo-700 to-fuchsia-800 p-5 shadow-glow">
        <div className="absolute -right-10 -top-12 h-40 w-40 rounded-full bg-white/10 blur-2xl" />
        <div className="relative">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-semibold uppercase tracking-widest text-indigo-200">
              Jami balansingiz
            </span>
            <span className="rounded-full bg-white/15 px-2.5 py-1 text-[10px] font-bold text-white">
              #{profile.rank ?? '—'} o‘rin
            </span>
          </div>
          <div className="mt-1 text-3xl font-black tracking-tight text-white">
            {money(profile.balance)} <span className="text-lg text-indigo-200">VD</span>
          </div>
          <div className="mt-4 flex items-center justify-between text-[11px] text-indigo-100">
            <span>{profile.level}-daraja · {profile.level_title}</span>
            <span>{profile.xp}/{profile.xp_to_next} XP</span>
          </div>
          <div className="mt-1.5">
            <Progress value={profile.xp} max={profile.xp_to_next} />
          </div>
          <div className="mt-4 flex gap-2">
            <Button
              onClick={() => run(api.work)}
              disabled={busy}
              className="flex-1 !bg-white !text-indigo-700 hover:!bg-indigo-50"
            >
              ⚡ Ishlash
            </Button>
            <Button
              onClick={() => run(api.tick)}
              disabled={busy}
              variant="ghost"
              className="!border-white/20 !bg-white/10 !text-white"
            >
              📈 Daromad
            </Button>
          </div>
        </div>
      </section>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatBox icon="🏬" label="Filiallar" value={String(business.branch_count)} />
        <StatBox icon="🧑‍💼" label="Xodimlar" value={`${business.employee_count}/${business.max_employees}`} />
        <StatBox icon="💸" label="Har davr daromad" value={`${money(business.income_per_tick)} VD`} color="text-emerald-300" />
        <StatBox icon="📦" label="Zaxira qiymati" value={`${money(business.inventory_value)} VD`} color="text-amber-300" />
      </div>

      <div className="grid grid-cols-3 gap-3">
        <button
          onClick={() => onNavigate('shop')}
          className="rounded-2xl border border-white/[0.06] bg-ink-800/80 p-3 text-center active:scale-95"
        >
          <span className="text-2xl">🛒</span>
          <p className="mt-1 text-xs font-semibold text-white">Savdo qilish</p>
        </button>
        <button
          onClick={() => onNavigate('branches')}
          className="rounded-2xl border border-white/[0.06] bg-ink-800/80 p-3 text-center active:scale-95"
        >
          <span className="text-2xl">🏗️</span>
          <p className="mt-1 text-xs font-semibold text-white">Filial ochish</p>
        </button>
        <button
          onClick={() => onNavigate('market')}
          className="rounded-2xl border border-white/[0.06] bg-ink-800/80 p-3 text-center active:scale-95"
        >
          <span className="text-2xl">🤝</span>
          <p className="mt-1 text-xs font-semibold text-white">Bozor</p>
        </button>
      </div>

      {nextBranch && (
        <Card className="border-brand-400/20 bg-gradient-to-r from-brand-600/15 to-transparent">
          <div className="flex items-center gap-3">
            <span className="text-2xl">{nextBranch.emoji}</span>
            <div className="flex-1">
              <p className="text-sm font-bold text-white">Keyingi maqsad: {nextBranch.name}</p>
              <p className="text-[11px] text-slate-400">
                {nextBranch.unlock_level}-darajada ochiladi · asosiy narxi {money(nextBranch.base_cost)} VD
              </p>
            </div>
            <button onClick={() => onNavigate('branches')} className="text-brand-400">→</button>
          </div>
        </Card>
      )}

      <Card>
        <SectionTitle title="So‘nggi savdolar" subtitle="Mahsulotlar bo‘yicha tushum" />
        {state.recent_sales.length === 0 ? (
          <Empty emoji="🛍️" text="Hali savdo yo‘q. Savdo bo‘limidan mahsulot soting." />
        ) : (
          <div className="space-y-2">
            {state.recent_sales.slice(0, 5).map((sale) => (
              <div key={sale.id} className="flex items-center gap-3 rounded-xl bg-white/[0.03] p-2.5">
                <span className="text-xl">{sale.emoji}</span>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-xs font-semibold text-white">
                    {sale.product_name} × {sale.quantity}
                  </p>
                  <p className="text-[10px] text-slate-500">{time(sale.created_at)}</p>
                </div>
                <div className="text-right">
                  <p className="text-xs font-bold text-emerald-300">+{money(sale.revenue)}</p>
                  <p className="text-[10px] text-slate-500">foyda {money(sale.profit)}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card>
        <SectionTitle title="Pul harakatlari" subtitle="Virtual dollar (VD) hisobi" />
        {state.recent_transactions.length === 0 ? (
          <Empty emoji="📒" text="Hali operatsiyalar yo‘q" />
        ) : (
          <div className="space-y-1.5">
            {state.recent_transactions.slice(0, 6).map((item) => (
              <div key={item.id} className="flex items-center gap-3 py-1.5">
                <span className="text-base">{item.amount >= 0 ? '⬆️' : '⬇️'}</span>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-xs text-slate-200">{item.description}</p>
                  <p className="text-[10px] text-slate-500">
                    {TRANSACTION_LABELS[item.kind] ?? item.kind} · {time(item.created_at)}
                  </p>
                </div>
                <span className={`text-xs font-bold ${item.amount >= 0 ? 'text-emerald-300' : 'text-rose-300'}`}>
                  {item.amount >= 0 ? '+' : ''}{money(item.amount)}
                </span>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
