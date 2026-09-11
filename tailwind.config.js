/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#0F172A',
        'primary-light': '#1E293B',
        accent: '#0D9488',
        'accent-hover': '#0F766E',
        'accent-light': '#10B981',
        'accent-lighter': '#D1FAE5',
        'bg-main': '#F8F9FA',
        'bg-card': '#FFFFFF',
        'text-secondary': '#64748B',
        'text-muted': '#94A3B8',
        'border-color': '#E2E8F0',
        'border-light': '#F1F5F9',
        success: '#10B981',
        warning: '#F59E0B',
        danger: '#EF4444',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'card': '0 1px 3px 0 rgb(0 0 0 / 0.02), 0 1px 2px -1px rgb(0 0 0 / 0.02)',
        'card-hover': '0 4px 6px -1px rgb(0 0 0 / 0.05), 0 2px 4px -2px rgb(0 0 0 / 0.05)',
        'elevated': '0 10px 15px -3px rgb(0 0 0 / 0.05), 0 4px 6px -4px rgb(0 0 0 / 0.05)',
      },
    },
  },
  plugins: [],
}
