// Lavozimlar va filial turlari haqidagi ma'lumotlar backend'dagi
// app/game.py konstantalari bilan bir xil bo'lishi kerak.

export interface RoleInfo {
  key: string
  name: string
  emoji: string
  unlock_level: number
  hire_cost: number
  salary: number
  description: string
}

export const ROLES: RoleInfo[] = [
  {
    key: 'cashier',
    name: 'Kassir',
    emoji: '🧑‍💼',
    unlock_level: 1,
    hire_cost: 600,
    salary: 18,
    description: 'Har davrda qo‘shimcha 45 VD daromad',
  },
  {
    key: 'seller',
    name: 'Sotuvchi',
    emoji: '🛍️',
    unlock_level: 2,
    hire_cost: 900,
    salary: 26,
    description: 'Qo‘shimcha 80 VD daromad, talab +3%',
  },
  {
    key: 'logistician',
    name: 'Logist',
    emoji: '🚚',
    unlock_level: 2,
    hire_cost: 1200,
    salary: 32,
    description: 'Ulgurji xarid narxi 10% arzon',
  },
  {
    key: 'manager',
    name: 'Menejer',
    emoji: '📊',
    unlock_level: 3,
    hire_cost: 1800,
    salary: 55,
    description: 'Barcha filiallar daromadi +15%',
  },
  {
    key: 'marketer',
    name: 'Marketingchi',
    emoji: '📣',
    unlock_level: 3,
    hire_cost: 1500,
    salary: 40,
    description: 'Savdo narxi va talabi +8%',
  },
]

export interface BranchInfo {
  key: string
  name: string
  emoji: string
  unlock_level: number
  base_cost: number
  base_income: number
  description: string
}

export const BRANCH_TYPES: BranchInfo[] = [
  {
    key: 'small_shop',
    name: 'Kichik do‘kon',
    emoji: '🏪',
    unlock_level: 1,
    base_cost: 3500,
    base_income: 90,
    description: 'Kichik, lekin barqaror daromad manbai',
  },
  {
    key: 'supermarket',
    name: 'Supermarket',
    emoji: '🏬',
    unlock_level: 3,
    base_cost: 9000,
    base_income: 320,
    description: 'Keng assortiment va yuqori talab',
  },
  {
    key: 'boutique',
    name: 'Butik',
    emoji: '🛍️',
    unlock_level: 4,
    base_cost: 14000,
    base_income: 480,
    description: 'Premium mahsulotlar uchun joy',
  },
  {
    key: 'mall',
    name: 'Savdo markazi',
    emoji: '🏢',
    unlock_level: 6,
    base_cost: 25000,
    base_income: 950,
    description: 'Haqiqiy imperiyasining markazi',
  },
]

export const TRANSACTION_LABELS: Record<string, string> = {
  start_bonus: 'Boshlang‘ich kapital',
  sale: 'Savdo',
  restock: 'Xarid',
  hire: 'Ishga olish',
  fire: 'Ishdan bo‘shatish',
  branch: 'Filial',
  tick_income: 'Biznes daromadi',
  tick_salary: 'Maosh',
  work: 'Mehnat',
  market_list: 'Bozor e‘loni',
  market_sale: 'Bozor savdosi',
  market_buy: 'Bozor xaridi',
  market_cancel: 'E‘lon bekor qilindi',
}
