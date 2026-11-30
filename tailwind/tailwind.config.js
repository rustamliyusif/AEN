const config = {
      darkMode: "class",
      theme: {
        extend: {
          colors: {
            "on-tertiary-container": "#bf9f62",
            "on-surface": "#1a1c1e",
            "on-primary": "#ffffff",
            "on-secondary-fixed": "#00210f",
            "on-surface-variant": "#43474e",
            "surface-bright": "#faf9fc",
            "inverse-on-surface": "#f1f0f4",
            "surface-container-low": "#f4f3f7",
            "surface-container-highest": "#e3e2e5",
            "surface-container-high": "#e9e7eb",
            "on-primary-container": "#8ba4cf",
            "surface-variant": "#e3e2e5",
            "on-tertiary-fixed": "#261900",
            "primary-fixed": "#d5e3ff",
            "background": "#faf9fc",
            "error": "#ba1a1a",
            "secondary-fixed-dim": "#7ed99e",
            "tertiary-container": "#4c3602",
            "surface-dim": "#dad9dd",
            "on-secondary": "#ffffff",
            "primary": "#032448",
            "surface-tint": "#465f86",
            "tertiary-fixed-dim": "#e5c281",
            "secondary-fixed": "#9af6b8",
            "on-secondary-fixed-variant": "#00522d",
            "on-secondary-container": "#047240",
            "primary-container": "#1f3a5f",
            "surface": "#faf9fc",
            "surface-container-lowest": "#ffffff",
            "on-primary-fixed-variant": "#2d476d",
            "on-tertiary": "#ffffff",
            "on-error": "#ffffff",
            "on-background": "#1a1c1e",
            "outline-variant": "#c4c6cf",
            "secondary-container": "#97f3b5",
            "error-container": "#ffdad6",
            "outline": "#74777f",
            "on-tertiary-fixed-variant": "#5b430e",
            "primary-fixed-dim": "#aec8f4",
            "inverse-primary": "#aec8f4",
            "inverse-surface": "#2f3033",
            "secondary": "#006d3d",
            "surface-container": "#efedf1",
            "on-primary-fixed": "#001c3b",
            "tertiary-fixed": "#ffdea4",
            "tertiary": "#312100",
            "on-error-container": "#93000a"
          },
          borderRadius: {
            DEFAULT: "1rem",
            lg: "2rem",
            xl: "3rem",
            full: "9999px"
          },
          spacing: {},
          fontFamily: {
            headline: ["Plus Jakarta Sans"],
            body: ["Inter"],
            label: ["Inter"]
          }
        }
      }
    };

config.content = ['../templates/**/*.html', '../core/**/*.py'];
config.plugins = [require('@tailwindcss/forms'), require('@tailwindcss/container-queries')];

module.exports = config;
