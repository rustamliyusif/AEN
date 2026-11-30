module.exports = {
  content: ['../templates/**/*.html', '../core/**/*.py'],
  theme: {
    extend: {
      colors: {
        pine: { DEFAULT: '#2F4542', deep: '#243634' },
        teal: '#48625F',
        sand: { DEFAULT: '#B29D7E', light: '#E8DFD0', pale: '#F5F1EA' },
        mist: '#EEF3F1',
        ink: '#1C2826',
        muted: '#55625F',
      },
      fontFamily: {
        display: ['Unbounded', 'system-ui', 'sans-serif'],
        body: ['Onest', 'system-ui', 'sans-serif'],
      },
      maxWidth: {
        page: '78rem',
      },
    },
  },
  plugins: [require('@tailwindcss/forms')],
};
