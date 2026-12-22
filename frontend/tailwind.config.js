/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#071527',
          900: '#0F2744',
          800: '#16355B',
          700: '#1E4676',
          600: '#2B5B84',
          100: '#E6EEF6',
          50: '#F2F6FA',
        },
        slatebg: '#F4F6F9',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 3px rgba(15, 39, 68, 0.06), 0 1px 2px rgba(15, 39, 68, 0.04)',
        elevated: '0 10px 30px -10px rgba(15, 39, 68, 0.14)',
      },
    },
  },
  plugins: [],
}
