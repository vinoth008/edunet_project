/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        obsidian: '#070B14',
        surface: '#0F172A',
        panel: '#111C33',
        cyanGlow: '#06B6D4',
        aiPurple: '#8B5CF6',
      },
    },
  },
  plugins: [],
}
