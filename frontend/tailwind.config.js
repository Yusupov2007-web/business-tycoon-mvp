/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: {
          950: '#080b18',
          900: '#0d1224',
          800: '#141b34',
          700: '#1e2748',
        },
        brand: {
          400: '#818cf8',
          500: '#6366f1',
          600: '#4f46e5',
        },
        money: '#34d399',
      },
      boxShadow: {
        glow: '0 0 30px rgba(99, 102, 241, 0.25)',
        card: '0 12px 32px rgba(0, 0, 0, 0.28)',
      },
      keyframes: {
        pop: {
          '0%': { transform: 'scale(0.9)', opacity: '0' },
          '100%': { transform: 'scale(1)', opacity: '1' },
        },
      },
      animation: {
        pop: 'pop 180ms ease-out',
      },
    },
  },
  plugins: [],
}
