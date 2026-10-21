/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './App.{js,jsx,ts,tsx}',
    './src/**/*.{js,jsx,ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // Navy Palette
        'navy-dark': '#02172B',
        'navy-mid': '#04325A',
        'navy-light': '#1A3D5C',

        // Sky Blue
        'sky-blue': '#86B5FA',
        'sky-light': '#A8C7FB',

        // Risk Colors
        'risk-green': '#00C896',
        'risk-green-bg': '#003D2E',
        'risk-amber': '#F5A623',
        'risk-amber-bg': '#3D2800',
        'risk-red': '#F8635B',
        'risk-red-bg': '#3D0A07',

        // Danger (Coral Red)
        danger: '#F8635B',
        'danger-bg': '#3D0A07',

        // Neutral
        blush: '#FEECEB',

        // Backgrounds
        'bg-main': '#071A2B',
        'bg-surface': '#0D2640',
        'bg-elevated': '#132E4A',

        // Borders
        'border-default': '#1A3D5C',
        'border-focus': '#86B5FA',
        'border-error': '#F8635B',

        // Text
        'text-primary': '#FFFFFF',
        'text-secondary': '#A8C7FB',
        'text-disabled': '#4A5A6A',
        'text-inverse': '#02172B',
      },
      fontFamily: {
        regular: ['Inter-Regular'],
        medium: ['Inter-Medium'],
        semibold: ['Inter-SemiBold'],
        bold: ['Inter-Bold'],
      },
    },
  },
  plugins: [],
};
