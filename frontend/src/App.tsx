import { useCallback, useEffect, useRef, useState } from 'react'
import { api, websocketUrl } from './api'
import { BottomNav } from './components/BottomNav'
import { LoadingScreen } from './components/ui'
import { Toast, type ToastMessage } from './components/Toast'
import { TopBar } from './components/TopBar'
import { haptic, initTelegram } from './telegram'
import type { ActionResult, GameState, Tab } from './types'
import { Branches } from './pages/Branches'
import { Dashboard } from './pages/Dashboard'
import { Market } from './pages/Market'
import { Profile } from './pages/Profile'
import { Rating } from './pages/Rating'
import { Shop } from './pages/Shop'
import { Staff } from './pages/Staff'

export default function App() {
  const [state, setState] = useState<GameState | null>(null)
  const [tab, setTab] = useState<Tab>('home')
  const [toast, setToast] = useState<ToastMessage | null>(null)
  const [busy, setBusy] = useState(false)
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState<string | null>(null)
  const refreshTimer = useRef<number | undefined>(undefined)

  const load = useCallback(async () => {
    const data = await api.state()
    setState(data)
  }, [])

  useEffect(() => {
    initTelegram()
    load()
      .then(() => setLoadError(null))
      .catch((error: unknown) => {
        const message = error instanceof Error ? error.message : 'Serverga ulanib bo‘lmadi'
        setLoadError(message)
        setToast({ message, kind: 'error' })
      })
      .finally(() => setLoading(false))
  }, [load])

  // WebSocket orqali daromad, bozor va reyting o'zgarishlarini real vaqtda olamiz.
  useEffect(() => {
    let socket: WebSocket | null = null
    let reconnectTimer: number | undefined

    const connect = () => {
      try {
        socket = new WebSocket(websocketUrl())
      } catch {
        reconnectTimer = window.setTimeout(connect, 3000)
        return
      }
      socket.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data) as { type: string }
          if (payload.type === 'connected' || payload.type === 'pong') return
          window.clearTimeout(refreshTimer.current)
          refreshTimer.current = window.setTimeout(() => {
            load().catch(() => undefined)
          }, 350)
        } catch {
          // Noto'g'ri formatdagi xabar e'tiborsiz qoldiriladi.
        }
      }
      socket.onclose = () => {
        reconnectTimer = window.setTimeout(connect, 3000)
      }
    }

    connect()
    return () => {
      window.clearTimeout(reconnectTimer)
      window.clearTimeout(refreshTimer.current)
      socket?.close()
    }
  }, [load])

  useEffect(() => {
    if (!toast) return
    const timer = window.setTimeout(() => setToast(null), 3600)
    return () => window.clearTimeout(timer)
  }, [toast])

  const run = useCallback(
    async (action: () => Promise<ActionResult>) => {
      setBusy(true)
      try {
        const result = await action()
        setToast({ message: result.message, kind: 'ok' })
        haptic('success')
        await load()
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Noma’lum xatolik'
        setToast({ message, kind: 'error' })
        haptic('error')
      } finally {
        setBusy(false)
      }
    },
    [load],
  )

  const go = (next: Tab) => {
    setTab(next)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  if (!state) {
    if (loading) return <LoadingScreen />
    const isAuthError =
      !!loadError &&
      (loadError.toLowerCase().includes('avtorizatsiya') ||
        loadError.toLowerCase().includes('initdata') ||
        loadError.toLowerCase().includes('401'))
    return (
      <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-ink-950 px-6 text-center">
        <span className="text-5xl">📡</span>
        <h1 className="text-lg font-bold text-white">
          {isAuthError ? 'Telegram orqali kirish kerak' : 'Server bilan aloqa yo‘q'}
        </h1>
        <p className="text-sm text-slate-400">
          {isAuthError
            ? "Bu o'yin Telegram Mini App ichida ochiladi. Botdagi “🎮 O'yinni ochish” tugmasini bosing. (Agar brauzerda sinamoqchi bo‘lsangiz, serverda DEV_MODE=true bo‘lishi kerak.)"
            : 'Backend ishga tushganligini va internet ulanishini tekshiring.'}
        </p>
        {loadError && <p className="text-xs text-rose-300">Xato: {loadError}</p>}
        <button
          onClick={() => {
            setLoading(true)
            load()
              .then(() => setLoadError(null))
              .catch((error: unknown) => {
                const message = error instanceof Error ? error.message : 'Qayta urinish muvaffaqiyatsiz'
                setLoadError(message)
                setToast({ message, kind: 'error' })
              })
              .finally(() => setLoading(false))
          }}
          className="rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white"
        >
          Qayta urinish
        </button>
        <Toast toast={toast} onClose={() => setToast(null)} />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-ink-950 pb-24 text-slate-100">
      <TopBar
        profile={state.profile}
        onProfile={() => go('profile')}
        onRating={() => go('rating')}
      />
      <main className="mx-auto max-w-lg space-y-4 px-3 pt-4">
        {tab === 'home' && (
          <Dashboard state={state} busy={busy} run={run} onNavigate={go} />
        )}
        {tab === 'shop' && <Shop state={state} busy={busy} run={run} />}
        {tab === 'staff' && <Staff state={state} busy={busy} run={run} />}
        {tab === 'branches' && <Branches state={state} busy={busy} run={run} />}
        {tab === 'market' && <Market state={state} busy={busy} run={run} />}
        {tab === 'rating' && <Rating state={state} busy={busy} run={run} />}
        {tab === 'profile' && <Profile state={state} busy={busy} run={run} />}
      </main>
      <BottomNav active={tab} onChange={go} />
      <Toast toast={toast} onClose={() => setToast(null)} />
    </div>
  )
}
