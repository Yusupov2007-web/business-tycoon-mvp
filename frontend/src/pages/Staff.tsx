import { useState } from 'react'
import { api } from '../api'
import { ROLES } from '../gameData'
import { money, shortDate } from '../format'
import { Button, Card, Empty, SectionTitle } from '../components/ui'
import type { PageProps } from '../types'

export function Staff({ state, busy, run }: PageProps) {
  const [branchId, setBranchId] = useState<number | undefined>(undefined)
  const { employees, business, profile } = state
  const monthlySalary = employees.reduce((sum, item) => sum + item.salary, 0)

  return (
    <div className="space-y-4">
      <Card className="bg-gradient-to-br from-sky-600/20 to-ink-800">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-400">Jamoangiz</p>
            <p className="mt-1 text-2xl font-black text-white">
              {business.employee_count} <span className="text-sm text-slate-400">/ {business.max_employees} xodim</span>
            </p>
            <p className="mt-1 text-[11px] text-slate-400">
              Har davrdagi maosh xarajati: <b className="text-rose-300">{money(monthlySalary)} VD</b>
            </p>
          </div>
          <span className="text-4xl">👥</span>
        </div>
      </Card>

      <section>
        <SectionTitle title="Ishlayotganlar" subtitle="Daromadga ta'siri hisoblanadi" />
        {employees.length === 0 ? (
          <Empty emoji="🧑‍💼" text="Hali xodim yo‘q. Quyidan birinchi xodimingizni yollang." />
        ) : (
          <div className="space-y-2">
            {employees.map((employee) => (
              <Card key={employee.id} className="!p-3">
                <div className="flex items-center gap-3">
                  <span className="grid h-10 w-10 place-items-center rounded-xl bg-white/5 text-xl">{employee.emoji}</span>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-bold text-white">{employee.role_name}</p>
                    <p className="truncate text-[10px] text-slate-500">
                      {employee.branch_name} · {shortDate(employee.hired_at)} dan
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-xs font-bold text-rose-300">−{money(employee.salary)} VD</p>
                    <p className="text-[9px] text-slate-500">maosh / davr</p>
                  </div>
                  <button
                    onClick={() => run(() => api.fire(employee.id))}
                    disabled={busy}
                    className="ml-1 rounded-lg bg-rose-500/10 px-2.5 py-1.5 text-xs text-rose-300 active:scale-95"
                    title="Ishdan bo'shatish"
                  >
                    ✕
                  </button>
                </div>
              </Card>
            ))}
          </div>
        )}
      </section>

      <section>
        <SectionTitle title="Yangi xodim yollash" subtitle="Har bir lavozim biznesga turlicha ta'sir qiladi" />
        {state.branches.length > 1 && (
          <select
            value={branchId ?? ''}
            onChange={(event) => setBranchId(event.target.value ? Number(event.target.value) : undefined)}
            className="mb-3 w-full rounded-xl border border-white/10 bg-ink-800 px-3 py-2.5 text-sm text-white"
          >
            <option value="">Asosiy do‘kon</option>
            {state.branches.filter((branch) => !branch.is_headquarters).map((branch) => (
              <option key={branch.id} value={branch.id}>{branch.emoji} {branch.name}</option>
            ))}
          </select>
        )}
        <div className="grid gap-3 sm:grid-cols-2">
          {ROLES.map((role) => {
            const locked = profile.level < role.unlock_level
            const full = business.employee_count >= business.max_employees
            const poor = profile.balance < role.hire_cost
            return (
              <Card key={role.key} className={locked ? 'opacity-55' : ''}>
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{role.emoji}</span>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className="text-sm font-bold text-white">{role.name}</h3>
                      {locked && (
                        <span className="rounded-md bg-amber-400/15 px-1.5 py-0.5 text-[9px] font-bold text-amber-300">
                          🔒 {role.unlock_level}-daraja
                        </span>
                      )}
                    </div>
                    <p className="mt-1 text-[11px] leading-relaxed text-slate-400">{role.description}</p>
                    <div className="mt-2 flex gap-3 text-[10px]">
                      <span className="text-amber-300">Yollash: {money(role.hire_cost)} VD</span>
                      <span className="text-rose-300">Maosh: {money(role.salary)} VD</span>
                    </div>
                  </div>
                </div>
                <Button
                  onClick={() => run(() => api.hire(role.key, branchId))}
                  disabled={busy || locked || full || poor}
                  className="mt-3 w-full !py-2"
                >
                  {locked ? `${role.unlock_level}-darajada ochiladi` : full ? 'Xodimlar limiti to‘ldi' : poor ? 'Balans yetarli emas' : 'Yollash'}
                </Button>
              </Card>
            )
          })}
        </div>
      </section>
    </div>
  )
}
