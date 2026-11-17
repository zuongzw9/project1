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
        snh: {
          blue: '#009fe8',
          pink: '#f19ec2',
          orange: '#f39800',
          purple: '#ae1987',
          lime: '#b2cb00'
        }
      }
    },
  },
  plugins: [],
}

