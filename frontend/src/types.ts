export type Tab = 'home' | 'shop' | 'staff' | 'branches' | 'market' | 'rating' | 'profile'

export interface Profile {
  telegram_id: number
  first_name: string
  username: string | null
  photo_url: string | null
  balance: number
  level: number
  level_title: string
  xp: number
  xp_to_next: number
  total_xp: number
  total_earned: number
  total_spent: number
  total_sales: number
  rank: number | null
  created_at: string
}

export interface Branch {
  id: number
  name: string
  kind: string
  kind_name: string
  emoji: string
  level: number
  is_headquarters: boolean
  employee_count: number
  income_per_tick: number
  created_at: string
}

export interface Employee {
  id: number
  role: string
  role_name: string
  emoji: string
  level: number
  salary: number
  branch_name: string
  hired_at: string
}

export interface InventoryItem {
  product_code: string
  name: string
  emoji: string
  category: string
  quantity: number
  average_cost: number
  retail_price: number
}

export interface CatalogItem {
  code: string
  name: string
  emoji: string
  category: string
  unlock_level: number
  wholesale_price: number
  retail_price: number
  can_sell: boolean
  in_stock: number
}

export interface Sale {
  id: number
  product_code: string
  product_name: string
  emoji: string
  quantity: number
  revenue: number
  profit: number
  created_at: string
}

export interface Transaction {
  id: number
  kind: string
  amount: number
  balance_after: number
  description: string
  created_at: string
}

export interface LeaderboardRow {
  rank: number
  telegram_id: number
  name: string
  username: string | null
  balance: number
  level: number
  is_me: boolean
}

export interface Listing {
  id: number
  seller_id: number
  seller_name: string
  product_code: string
  product_name: string
  emoji: string
  quantity: number
  price_per_unit: number
  total: number
  created_at: string
  is_mine: boolean
}

export interface BusinessSummary {
  branch_count: number
  employee_count: number
  income_per_tick: number
  inventory_value: number
  max_employees: number
}

export interface GameState {
  profile: Profile
  business: BusinessSummary
  branches: Branch[]
  employees: Employee[]
  inventory: InventoryItem[]
  catalog: CatalogItem[]
  recent_sales: Sale[]
  recent_transactions: Transaction[]
  leaderboard: LeaderboardRow[]
  market: Listing[]
  server_time: string
}

export interface ActionResult {
  ok: boolean
  message: string
  data?: Record<string, unknown> | null
}

export interface PageProps {
  state: GameState
  busy: boolean
  run: (action: () => Promise<ActionResult>) => Promise<void>
}
