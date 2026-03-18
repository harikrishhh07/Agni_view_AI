/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'fire-dark': '#0B0B0B',
        'fire-red': '#FF2E2E',
        'fire-orange': '#FF6B35',
        'fire-yellow': '#FFD700',
      },
      backgroundImage: {
        'gradient-fire': 'linear-gradient(135deg, #0B0B0B 0%, #1a0000 100%)',
        'gradient-fire-subtle': 'linear-gradient(135deg, #0B0B0B 0%, #2a0000 50%, #0B0B0B 100%)',
      },
      boxShadow: {
        'fire-glow': '0 0 20px rgba(255, 46, 46, 0.5)',
        'fire-glow-lg': '0 0 40px rgba(255, 46, 46, 0.8)',
        'fire-glow-intense': '0 0 60px rgba(255, 46, 46, 1)',
      },
      animation: {
        'pulse-fire': 'pulse-fire 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'blink-fire': 'blink-fire 0.5s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow-fire': 'glow-fire 3s ease-in-out infinite',
        'flicker': 'flicker 1.5s ease-in-out infinite',
      },
      keyframes: {
        'pulse-fire': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.5' },
        },
        'blink-fire': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0' },
        },
        'glow-fire': {
          '0%, 100%': {
            boxShadow: '0 0 20px rgba(255, 46, 46, 0.5)',
          },
          '50%': {
            boxShadow: '0 0 40px rgba(255, 46, 46, 0.8)',
          },
        },
        'flicker': {
          '0%, 19%, 21%, 23%, 25%, 54%, 56%, 100%': {
            textShadow: '0 0 10px rgba(255, 46, 46, 0.8), 0 0 20px rgba(255, 46, 46, 0.5)',
          },
          '20%, 24%, 55%': {
            textShadow: 'none',
          },
        },
      },
      transitionDuration: {
        '2000': '2000ms',
        '3000': '3000ms',
      },
    },
  },
  plugins: [],
};
