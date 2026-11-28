import { getInitData } from './telegram'
import type { ActionResult, GameState } from './types'

const API_BASE = import.meta.env.VITE_API_URL || '/api'
const DEV_USER_ID = import.meta.env.VITE_DEV_USER_ID || '1001'

function requestHeaders(): Record<string, string> {
  const initData = getInitData()
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (initData) {
    headers['X-Telegram-Init-Data'] = initData
  } else if (DEV_USER_ID) {
    // Telegram oynasida initData bo'lmaganda demo kirish ishlatiladi.
    // Backendda DEV_MODE=false bo'lsa, bu sarlavha rad etiladi.
    headers['X-Dev-User-Id'] = DEV_USER_ID
  }
  return headers
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { ...requestHeaders(), ...options.headers },
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: 'Tarmoq xatosi' }))
    throw new Error(payload.detail ?? `HTTP ${response.status}`)
  }
  return response.json() as Promise<T>
}

function post<T>(path: string, body?: unknown): Promise<T> {
  return request<T>(path, {
    method: 'POST',
    body: body === undefined ? undefined : JSON.stringify(body),
  })
}

export const api = {
  state: () => request<GameState>('/state'),
  sell: (product_code: string, quantity: number) =>
    post<ActionResult>('/sell', { product_code, quantity }),
  restock: (product_code: string, quantity: number) =>
    post<ActionResult>('/restock', { product_code, quantity }),
  work: () => post<ActionResult>('/work'),
  tick: () => post<ActionResult>('/tick'),
  hire: (role: string, branch_id?: number) =>
    post<ActionResult>('/employees', { role, branch_id }),
  fire: (employee_id: number) => request<ActionResult>(`/employees/${employee_id}`, { method: 'DELETE' }),
  openBranch: (kind: string, name?: string) => post<ActionResult>('/branches', { kind, name }),
  upgradeBranch: (branch_id: number) => post<ActionResult>(`/branches/${branch_id}/upgrade`),
  createListing: (product_code: string, quantity: number, price_per_unit: number) =>
    post<ActionResult>('/market', { product_code, quantity, price_per_unit }),
  buyListing: (listing_id: number) => post<ActionResult>(`/market/${listing_id}/buy`),
  cancelListing: (listing_id: number) =>
    request<ActionResult>(`/market/${listing_id}`, { method: 'DELETE' }),
}

export function websocketUrl(): string {
  const base = API_BASE.startsWith('http')
    ? new URL(API_BASE)
    : new URL(API_BASE, window.location.origin)
  const protocol = base.protocol === 'https:' ? 'wss:' : 'ws:'
  const url = new URL(`${protocol}//${base.host}/ws/game`)
  const initData = getInitData()
  if (initData) {
    url.searchParams.set('init_data', initData)
  } else if (DEV_USER_ID) {
    url.searchParams.set('dev_user_id', DEV_USER_ID)
  }
  return url.toString()
}
