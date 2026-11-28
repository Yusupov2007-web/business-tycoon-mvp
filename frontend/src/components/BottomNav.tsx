import type { Tab } from '../types'

const items: { key: Tab; label: string; icon: string }[] = [
  { key: 'home', label: 'Boshqaruv', icon: '🏠' },
  { key: 'shop', label: 'Savdo', icon: '🛒' },
  { key: 'staff', label: 'Xodimlar', icon: '🧑‍💼' },
  { key: 'branches', label: 'Filiallar', icon: '🏬' },
  { key: 'market', label: 'Bozor', icon: '🔄' },
  { key: 'rating', label: 'Reyting', icon: '🏆' },
]

export function BottomNav({ active, onChange }: { active: Tab; onChange: (tab: Tab) => void }) {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-30 border-t border-white/[0.07] bg-ink-950/95 px-1 pb-[max(6px,env(safe-area-inset-bottom))] pt-2 backdrop-blur-xl">
      <div className="mx-auto grid max-w-lg grid-cols-6">
        {items.map((item) => {
          const selected = active === item.key
          return (
            <button
              key={item.key}
              onClick={() => onChange(item.key)}
              className={`flex flex-col items-center gap-0.5 rounded-xl py-1.5 transition active:scale-95 ${
                selected ? 'bg-brand-500/15' : ''
              }`}
            >
              <span className={`text-lg leading-none ${selected ? '' : 'opacity-50 grayscale'}`}>
                {item.icon}
              </span>
              <span className={`text-[9px] font-semibold ${selected ? 'text-brand-400' : 'text-slate-500'}`}>
                {item.label}
              </span>
            </button>
          )
        })}
      </div>
    </nav>
  )
}
