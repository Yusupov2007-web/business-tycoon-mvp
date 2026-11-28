import { useState } from 'react'
import { api } from '../api'
import { money } from '../format'
import { Card, Empty, SectionTitle, Button } from '../components/ui'
import type { PageProps } from '../types'

export function Shop({ state, busy, run }: PageProps) {
  const [quantities, setQuantities] = useState<Record<string, number>>({})
  const quantityOf = (code: string) => quantities[code] ?? 1
  const change = (code: string, delta: number) => {
    setQuantities((current) => ({
      ...current,
      [code]: Math.max(1, Math.min(999, quantityOf(code) + delta)),
    }))
  }

  const totalStock = state.inventory.reduce((sum, item) => sum + item.quantity, 0)

  return (
    <div className="space-y-4">
      <Card className="bg-gradient-to-br from-emerald-600/20 to-ink-800">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-400">Asosiy do‘kon zaxirasi</p>
            <p className="mt-1 text-2xl font-black text-white">{totalStock} <span className="text-sm text-slate-400">dona</span></p>
          </div>
          <span className="text-4xl">📦</span>
        </div>
        {state.inventory.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {state.inventory.map((item) => (
              <span key={item.product_code} className="rounded-lg bg-white/[0.06] px-2 py-1 text-[10px] text-slate-300">
                {item.emoji} {item.name}: <b className="text-white">{item.quantity}</b>
              </span>
            ))}
          </div>
        )}
      </Card>

      <section>
        <SectionTitle title="Mahsulotlar katalogi" subtitle="Soting yoki ulgurji xarid qiling" />
        {state.catalog.length === 0 ? (
          <Empty emoji="📦" text="Katalog hali yuklanmadi" />
        ) : (
          <div className="space-y-3">
            {state.catalog.map((product) => {
              const qty = quantityOf(product.code)
              const locked = !product.can_sell
              const estimated = product.retail_price * qty
              return (
                <Card key={product.code} className={locked ? 'opacity-60' : ''}>
                  <div className="flex items-start gap-3">
                    <div className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-white/5 text-2xl">
                      {product.emoji}
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <h3 className="truncate text-sm font-bold text-white">{product.name}</h3>
                        {locked && (
                          <span className="rounded-md bg-amber-400/15 px-1.5 py-0.5 text-[9px] font-bold text-amber-300">
                            🔒 {product.unlock_level}-daraja
                          </span>
                        )}
                      </div>
                      <p className="text-[10px] text-slate-500">{product.category}</p>
                      <div className="mt-2 flex gap-3 text-[11px]">
                        <span className="text-slate-400">Xarid: <b className="text-amber-300">{money(product.wholesale_price)}</b></span>
                        <span className="text-slate-400">Sotish: <b className="text-emerald-300">~{money(product.retail_price)}</b></span>
                      </div>
                    </div>
                    <div className="shrink-0 rounded-lg bg-brand-500/10 px-2 py-1 text-center">
                      <div className="text-[9px] text-slate-400">Zaxira</div>
                      <div className="text-sm font-bold text-white">{product.in_stock}</div>
                    </div>
                  </div>

                  <div className="mt-3 flex items-center gap-2">
                    <div className="flex items-center rounded-xl bg-white/5">
                      <button
                        onClick={() => change(product.code, -1)}
                        className="px-3 py-2 text-lg leading-none text-slate-300 active:scale-90"
                      >
                        −
                      </button>
                      <span className="w-8 text-center text-sm font-bold text-white">{qty}</span>
                      <button
                        onClick={() => change(product.code, 1)}
                        className="px-3 py-2 text-lg leading-none text-slate-300 active:scale-90"
                      >
                        +
                      </button>
                    </div>
                    <Button
                      onClick={() => run(() => api.sell(product.code, qty))}
                      disabled={busy || locked || product.in_stock < qty}
                      variant="success"
                      className="flex-1 !py-2"
                    >
                      Sotish · +{money(estimated)}
                    </Button>
                    <Button
                      onClick={() => run(() => api.restock(product.code, qty))}
                      disabled={busy || locked}
                      variant="ghost"
                      className="!py-2"
                    >
                      Xarid
                    </Button>
                  </div>
                </Card>
              )
            })}
          </div>
        )}
      </section>

      <p className="pb-2 text-center text-[10px] leading-relaxed text-slate-600">
        Narxlar bozor talabiga qarab ±12% o‘zgaradi. Barcha pullar virtual (VD).
      </p>
    </div>
  )
}
