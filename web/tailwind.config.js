import tailwindcssAnimate from 'tailwindcss-animate';

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Tailwind v4-official extra shades used by components (gray-750/850
        // are harmonized with the dark theme card tone, not Tailwind defaults)
        gray: {
          750: '#2a3441',
          850: '#161b21',
        },
        paper: {
          bg: '#faf9f6',
          ink: '#1f2933',
          card: '#ffffff',
          line: '#e5e7eb',
          accent: '#0f5132',
          amber: '#b45309',
        },
        sepia: {
          bg: '#f4ecd8',
          ink: '#3e3529',
          card: '#ede2cf',
          line: '#dccdb4',
          accent: '#8b5e34',
          muted: '#6b5e4f',
        },
        academicDark: {
          bg: '#121518',
          card: '#1b2026',
          ink: '#e2e8f0',
          line: '#2d3748',
          accent: '#34d3be',
        },
        islamic: {
          emerald: '#0f5132',
          gold: '#b45309',
          teal: '#004d40',
        }
      },
      boxShadow: {
        // Tailwind v4 official values (drop this block when migrating to v4)
        '2xs': '0 1px rgb(0 0 0 / 0.05)',
        xs: '0 1px 2px 0 rgb(0 0 0 / 0.05)',
      },
      backdropBlur: {
        xs: '4px',
      },
      borderWidth: {
        3: '3px',
      },
      scale: {
        102: '1.02',
      },
      keyframes: {
        fadeIn: {
          from: { opacity: '0' },
          to: { opacity: '1' },
        },
      },
      animation: {
        fadeIn: 'fadeIn 0.3s ease-out',
      },
      fontFamily: {
        quran: ['"Amiri Quran"', '"Scheherazade New"', '"Amiri"', 'serif'],
        amiri: ['"Amiri"', '"Scheherazade New"', '"Traditional Arabic"', '"Segoe UI"', 'serif'],
        arabic: ['"Amiri"', '"Scheherazade New"', '"Traditional Arabic"', '"Segoe UI"', 'serif'],
        bengali: ['"Noto Serif Bengali"', '"Hind Siliguri"', 'serif'],
        sans: ['"Hind Siliguri"', '"Noto Sans Bengali"', 'sans-serif'],
      },
      maxWidth: {
        'reading': '740px',
        'study': '1100px',
        'mushaf': '800px',
      }
    },
  },
  plugins: [tailwindcssAnimate],
}
