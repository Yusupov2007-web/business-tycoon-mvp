import { useState } from 'react'
import { api } from '../api'
import { BRANCH_TYPES } from '../gameData'
import { money, shortDate } from '../format'
import { Button, Card, Empty, SectionTitle } from '../components/ui'
import type { PageProps } from '../types'

export function Branches({ state, busy, run }: PageProps) {
  const [selectedKind, setSelectedKind] = useState('small_shop')
  const [name, setName] = useState('')
  const count = state.branches.length
  const selected = BRANCH_TYPES.find((item) => item.key === selectedKind) ?? BRANCH_TYPES[0]
  const cost = Math.round(selected.base_cost * Math.pow(1.6, count))

  return (
    <div className="space-y-4">
      <Card className="bg-gradient-to-br from-fuchsia-600/20 to-ink-800">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-400">Biznes tarmog‘ingiz</p>
            <p className="mt-1 text-2xl font-black text-white">{count} <span className="text-sm text-slate-400">filial</span></p>
            <p className="mt-1 text-[11px] text-slate-400">
              Jami daromad: <b className="text-emerald-300">{money(state.business.income_per_tick)} VD</b> / davr
            </p>
          </div>
          <span className="text-4xl">🏢</span>
        </div>
      </Card>

      <section>
        <SectionTitle title="Filiallaringiz" subtitle="Daromad va rivojlanish darajasi" />
        {state.branches.length === 0 ? (
          <Empty emoji="🏬" text="Hali filial yo‘q" />
        ) : (
          <div className="space-y-3">
            {state.branches.map((branch) => {
              const upgradeCost = Math.round(
                (BRANCH_TYPES.find((item) => item.key === branch.kind)?.base_cost ?? 3500) * branch.level * 0.6
              )
              return (
                <Card key={branch.id}>
                  <div className="flex items-start gap-3">
                    <span className="grid h-11 w-11 place-items-center rounded-xl bg-white/5 text-2xl">{branch.emoji}</span>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <h3 className="truncate text-sm font-bold text-white">{branch.name}</h3>
                        {branch.is_headquarters && (
                          <span className="rounded-md bg-brand-500/20 px-1.5 py-0.5 text-[9px] font-bold text-brand-300">BOSH QARORGOH</span>
                        )}
                      </div>
                      <p className="text-[10px] text-slate-500">
                        {branch.kind_name} · {branch.level}-daraja · {shortDate(branch.created_at)} dan
                      </p>
                      <div className="mt-2 flex flex-wrap gap-3 text-[11px]">
                        <span className="text-slate-400">Daromad: <b className="text-emerald-300">{money(branch.income_per_tick)} VD</b></span>
                        <span className="text-slate-400">Xodim: <b className="text-white">{branch.employee_count}</b></span>
                      </div>
                    </div>
                  </div>
                  {branch.level < 10 && (
                    <Button
                      onClick={() => run(() => api.upgradeBranch(branch.id))}
                      disabled={busy || state.profile.balance < upgradeCost}
                      variant="ghost"
                      className="mt-3 w-full !py-2"
                    >
                      ⬆️ Rivojlantirish · {money(upgradeCost)} VD
                    </Button>
                  )}
                </Card>
              )
            })}
          </div>
        )}
      </section>

      <section>
        <SectionTitle title="Yangi filial ochish" subtitle="Har keyingi filial qimmatroq bo‘ladi" />
        <Card>
          <div className="grid grid-cols-2 gap-2">
            {BRANCH_TYPES.map((type) => {
              const locked = state.profile.level < type.unlock_level
              const price = Math.round(type.base_cost * Math.pow(1.6, count))
              return (
                <button
                  key={type.key}
                  onClick={() => setSelectedKind(type.key)}
                  className={`rounded-xl border p-3 text-left transition active:scale-95 ${
                    selectedKind === type.key
                      ? 'border-brand-400/60 bg-brand-500/15'
                      : 'border-white/[0.06] bg-white/[0.03]'
                  } ${locked ? 'opacity-50' : ''}`}
                >
                  <span className="text-xl">{type.emoji}</span>
                  <p className="mt-1 truncate text-xs font-bold text-white">{type.name}</p>
                  <p className="text-[10px] text-slate-500">
                    {locked ? `🔒 ${type.unlock_level}-daraja` : `${money(price)} VD`}
                  </p>
                </button>
              )
            })}
          </div>
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            maxLength={120}
            placeholder="Filial nomi (ixtiyoriy)"
            className="mt-3 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2.5 text-sm text-white placeholder:text-slate-600"
          />
          <Button
            onClick={async () => {
              await run(() => api.openBranch(selectedKind, name.trim() || undefined))
              setName('')
            }}
            disabled={
              busy ||
              state.profile.level < selected.unlock_level ||
              state.profile.balance < cost
            }
            className="mt-3 w-full"
          >
            🏗️ Ochish · {money(cost)} VD
          </Button>
          <p className="mt-2 text-center text-[10px] text-slate-600">{selected.description}</p>
        </Card>
      </section>
    </div>
  )
}
