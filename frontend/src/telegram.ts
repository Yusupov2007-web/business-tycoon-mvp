// Telegram WebApp bilan ishlash uchun yengil qatlam.

interface HapticFeedback {
  impactOccurred(type: 'light' | 'medium' | 'heavy' | 'rigid' | 'soft'): void
  notificationOccurred(type: 'error' | 'success' | 'warning'): void
  selectionChanged(): void
}

interface TelegramWebApp {
  initData: string
  ready(): void
  expand(): void
  setHeaderColor(color: string): void
  setBackgroundColor(color: string): void
  enableClosingConfirmation?(): void
  showAlert?(message: string): void
  HapticFeedback?: HapticFeedback
}

declare global {
  interface Window {
    Telegram?: { WebApp: TelegramWebApp }
  }
}

export const webApp = typeof window !== 'undefined' ? window.Telegram?.WebApp : undefined

export function initTelegram(): void {
  if (!webApp) return
  webApp.ready()
  webApp.expand()
  webApp.setHeaderColor('#0d1224')
  webApp.setBackgroundColor('#080b18')
}

export function getInitData(): string {
  return webApp?.initData ?? ''
}

export function showNativeMessage(message: string): void {
  if (webApp?.showAlert) {
    webApp.showAlert(message)
  } else {
    window.alert(message)
  }
}

export function haptic(type: 'success' | 'error' | 'light' = 'light'): void {
  const feedback = webApp?.HapticFeedback
  if (!feedback) return
  if (type === 'success') feedback.notificationOccurred('success')
  else if (type === 'error') feedback.notificationOccurred('error')
  else feedback.impactOccurred('light')
}
