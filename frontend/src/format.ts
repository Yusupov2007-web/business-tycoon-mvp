const moneyFormatter = new Intl.NumberFormat('uz-UZ', {
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
})

export function money(value: number): string {
  return moneyFormatter.format(value)
}

export function compactMoney(value: number): string {
  if (Math.abs(value) >= 1_000_000) return `${money(value / 1_000_000)} M`
  if (Math.abs(value) >= 1_000) return `${money(value / 1_000)} ming`
  return money(value)
}

export function time(iso: string): string {
  return new Date(iso).toLocaleTimeString('uz-UZ', {
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function shortDate(iso: string): string {
  return new Date(iso).toLocaleDateString('uz-UZ', {
    day: '2-digit',
    month: 'short',
  })
}
