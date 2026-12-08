/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        forest: {
          50: '#eef7f2',
          100: '#d5ece0',
          200: '#aedac3',
          300: '#7ac09f',
          400: '#45a179',
          500: '#24825c',
          600: '#196749',
          700: '#15523b',
          800: '#124230',
          900: '#0f3628',
          950: '#071f16',
        },
        moss: {
          50: '#f4f8ec',
          100: '#e6efd4',
          400: '#8fb843',
          500: '#729c28',
          600: '#587c1c',
        },
        paddy: {
          sand: '#f7f6f1',
          mist: '#f1f5f2',
          gold: '#d99b26',
        },
        canvas: '#F5F7F5',
        surface: '#FFFFFF',
        borderSoft: '#E3EAE5',
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', '"Inter"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.25rem',
      },
      boxShadow: {
        soft: '0 8px 30px -12px rgba(7, 31, 22, 0.10)',
        card: '0 1px 3px rgba(7, 31, 22, 0.06), 0 6px 18px -6px rgba(7, 31, 22, 0.08)',
      },
    },
  },
  plugins: [],
};
