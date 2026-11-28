import { useState } from 'react'
import { api } from '../api'
import { money, time } from '../format'
import { Button, Card, Empty, SectionTitle } from '../components/ui'
import type { PageProps } from '../types'

export function Market({ state, busy, run }: PageProps) {
  const available = state.catalog.filter((item) => item.in_stock > 0)
  const [productCode, setProductCode] = useState(available[0]?.code ?? 'bread')
  const [quantity, setQuantity] = useState(10)
  const selected = available.find((item) => item.code === productCode)
  const [price, setPrice] = useState<number>(selected?.retail_price ?? 2)
  const total = price * quantity

  const chooseProduct = (code: string) => {
    setProductCode(code)
    const product = available.find((item) => item.code === code)
    if (product) setPrice(product.retail_price)
  }

  return (
    <div className="space-y-4">
      <Card className="border-emerald-400/20 bg-gradient-to-br from-emerald-600/20 to-ink-800">
        <div className="flex items-start gap-3">
          <span className="text-3xl">🤝</span>
          <div>
            <h2 className="text-sm font-bold text-white">O'yinchilar bozori</h2>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-300">
              Mahsulotingizni boshqa tadbirkorlarga soting yoki ularnikini xarid qiling.
              Barcha operatsiyalar faqat <b className="text-emerald-300">virtual VD</b> bilan amalga oshiriladi.
            </p>
          </div>
        </div>
      </Card>

      <section>
        <SectionTitle title="E'lon yaratish" subtitle="Mahsulot e'lon vaqtida zaxiradan ajratiladi" />
        <Card>
          {available.length === 0 ? (
            <Empty emoji="📦" text="Sotish uchun mahsulot yo‘q — avval xarid qiling" />
          ) : (
            <>
              <label className="text-[10px] uppercase tracking-wide text-slate-500">Mahsulot</label>
              <select
                value={productCode}
                onChange={(event) => chooseProduct(event.target.value)}
                className="mt-1 w-full rounded-xl border border-white/10 bg-ink-900 px-3 py-2.5 text-sm text-white"
              >
                {available.map((item) => (
                  <option key={item.code} value={item.code}>
                    {item.emoji} {item.name} · zaxira {item.in_stock}
                  </option>
                ))}
              </select>
              <div className="mt-3 grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[10px] uppercase tracking-wide text-slate-500">Miqdor</label>
                  <input
                    type="number"
                    min={1}
                    max={selected?.in_stock ?? 1}
                    value={quantity}
                    onChange={(event) => setQuantity(Math.max(1, Number(event.target.value)))}
                    className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2.5 text-sm text-white"
                  />
                </div>
                <div>
                  <label className="text-[10px] uppercase tracking-wide text-slate-500">Dona narxi (VD)</label>
                  <input
                    type="number"
                    min={0.01}
                    step={0.01}
                    value={price}
                    onChange={(event) => setPrice(Math.max(0.01, Number(event.target.value)))}
                    className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2.5 text-sm text-white"
                  />
                </div>
              </div>
              <div className="mt-3 flex items-center justify-between rounded-xl bg-white/[0.03] px-3 py-2">
                <span className="text-[11px] text-slate-400">Jami qiymat</span>
                <span className="text-sm font-black text-emerald-300">{money(total)} VD</span>
              </div>
              <Button
                onClick={() => run(() => api.createListing(productCode, quantity, price))}
                disabled={busy || quantity > (selected?.in_stock ?? 0)}
                className="mt-3 w-full"
              >
                📢 Bozorga qo‘yish
              </Button>
            </>
          )}
        </Card>
      </section>

      <section>
        <SectionTitle title="Faol e'lonlar" subtitle={`${state.market.length} ta taklif`} />
        {state.market.length === 0 ? (
          <Empty emoji="📭" text="Hozircha e'lon yo‘q" />
        ) : (
          <div className="space-y-3">
            {state.market.map((listing) => (
              <Card key={listing.id}>
                <div className="flex items-start gap-3">
                  <span className="grid h-11 w-11 place-items-center rounded-xl bg-white/5 text-2xl">{listing.emoji}</span>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-bold text-white">
                      {listing.product_name} × {listing.quantity}
                    </p>
                    <p className="truncate text-[10px] text-slate-500">
                      {listing.is_mine ? 'Sizning e’loningiz' : listing.seller_name} · {time(listing.created_at)}
                    </p>
                    <p className="mt-1.5 text-xs font-bold text-emerald-300">
                      {money(listing.price_per_unit)} VD / dona
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-black text-white">{money(listing.total)}</p>
                    <p className="text-[9px] text-slate-500">VD jami</p>
                  </div>
                </div>
                {listing.is_mine ? (
                  <Button
                    onClick={() => run(() => api.cancelListing(listing.id))}
                    disabled={busy}
                    variant="danger"
                    className="mt-3 w-full !py-2"
                  >
                    Bekor qilish va zaxiraga qaytarish
                  </Button>
                ) : (
                  <Button
                    onClick={() => run(() => api.buyListing(listing.id))}
                    disabled={busy || state.profile.balance < listing.total}
                    className="mt-3 w-full !py-2"
                  >
                    {state.profile.balance < listing.total ? 'Balans yetarli emas' : 'Sotib olish'}
                  </Button>
                )}
              </Card>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
