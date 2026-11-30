const v = (name) => `rgb(var(--c-${name}) / <alpha-value>)`;

module.exports = {
  darkMode: 'class',
  content: ['../templates/**/*.html', '../core/**/*.py'],
  theme: {
    extend: {
      colors: {
        page: v('page'),
        surface: v('surface'),
        mist: v('mist'),
        ink: v('ink'),
        muted: v('muted'),
        line: v('line'),
        brand: v('brand'),
        pine: { DEFAULT: '#2F4542', deep: v('pine-deep') },
        teal: '#48625F',
        sand: { DEFAULT: '#B29D7E', light: v('sand-light'), pale: v('sand-pale') },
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
