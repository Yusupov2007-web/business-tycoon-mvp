import { money, shortDate } from '../format'
import { Card, Progress, SectionTitle, StatBox } from '../components/ui'
import type { PageProps } from '../types'

export function Profile({ state }: PageProps) {
  const { profile } = state
  const achievements = [
    { emoji: '🌱', name: 'Birinchi qadam', done: profile.total_sales >= 1 },
    { emoji: '🛒', name: '50 ta savdo', done: profile.total_sales >= 50 },
    { emoji: '🏬', name: 'Ikkinchi filial', done: state.business.branch_count >= 2 },
    { emoji: '👥', name: 'Besh xodim', done: state.business.employee_count >= 5 },
    { emoji: '💎', name: '100 000 VD', done: profile.balance >= 100000 },
    { emoji: '🤝', name: 'Bozor ishtirokchisi', done: state.market.length > 0 },
  ]

  return (
    <div className="space-y-4">
      <Card className="bg-gradient-to-br from-brand-600/25 to-ink-800">
        <div className="flex items-center gap-4">
          <div className="grid h-16 w-16 shrink-0 place-items-center overflow-hidden rounded-2xl bg-brand-600 text-2xl font-black text-white">
            {profile.photo_url ? (
              <img src={profile.photo_url} alt="Profil" className="h-full w-full object-cover" />
            ) : (
              profile.first_name.slice(0, 1).toUpperCase()
            )}
          </div>
          <div className="min-w-0">
            <h2 className="truncate text-lg font-black text-white">{profile.first_name}</h2>
            <p className="text-xs text-slate-400">
              {profile.username ? `@${profile.username}` : `ID: ${profile.telegram_id}`}
            </p>
            <p className="mt-1 text-[11px] font-semibold text-brand-300">
              {profile.level}-daraja · {profile.level_title}
            </p>
          </div>
        </div>
        <div className="mt-4 flex items-center justify-between text-[11px] text-slate-400">
          <span>Darajaga o‘tish</span>
          <span>{profile.xp} / {profile.xp_to_next} XP</span>
        </div>
        <div className="mt-1.5"><Progress value={profile.xp} max={profile.xp_to_next} /></div>
      </Card>

      <div className="grid grid-cols-2 gap-3">
        <StatBox icon="💵" label="Balans" value={`${money(profile.balance)} VD`} color="text-emerald-300" />
        <StatBox icon="📈" label="Jami daromad" value={`${money(profile.total_earned)} VD`} />
        <StatBox icon="💸" label="Jami xarajat" value={`${money(profile.total_spent)} VD`} color="text-rose-300" />
        <StatBox icon="🛍️" label="Sotilgan mahsulot" value={String(profile.total_sales)} />
      </div>

      <section>
        <SectionTitle title="Yutuqlar" subtitle="Biznes yo‘lidagi muvaffaqiyatlar" />
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {achievements.map((item) => (
            <Card key={item.name} className={`!p-3 ${item.done ? '' : 'opacity-40'}`}>
              <div className="text-2xl">{item.emoji}</div>
              <p className="mt-1 truncate text-[11px] font-bold text-white">{item.name}</p>
              <p className="text-[9px] text-slate-500">{item.done ? 'Erishildi ✅' : 'Hali emas'}</p>
            </Card>
          ))}
        </div>
      </section>

      <Card>
        <SectionTitle title="Ma'lumot" />
        <div className="space-y-2 text-[11px] text-slate-400">
          <div className="flex justify-between"><span>Qo‘shilgan sana</span><b className="text-slate-200">{shortDate(profile.created_at)}</b></div>
          <div className="flex justify-between"><span>Jami tajriba</span><b className="text-slate-200">{profile.total_xp} XP</b></div>
          <div className="flex justify-between"><span>Til</span><b className="text-slate-200">O‘zbekcha</b></div>
          <div className="flex justify-between"><span>Pul turi</span><b className="text-emerald-300">Virtual (VD)</b></div>
        </div>
        <div className="mt-3 rounded-xl bg-amber-400/10 p-3 text-[10px] leading-relaxed text-amber-200/90">
          ⚠️ O‘yindagi barcha pullar shartli virtual birliklardir. Haqiqiy pul tikish,
          yutish yoki almashtirish tizimi mavjud emas.
        </div>
      </Card>
    </div>
  )
}
