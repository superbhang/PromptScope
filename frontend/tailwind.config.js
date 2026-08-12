/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
    "./src/stitch_promptscope_llm_observatory/**/*.html"
  ],
  darkMode: 'class',
  theme: {
    extend: {
      "colors": {
          "inverse-primary": "#43617f",
          "secondary-fixed": "#f3daff",
          "tertiary-container": "#cca26d",
          "on-primary-container": "#21405c",
          "inverse-surface": "#e3e2e5",
          "inverse-on-surface": "#2f3033",
          "surface-container": "#1e2022",
          "on-secondary-fixed": "#2f004d",
          "primary-container": "#8eaccd",
          "on-tertiary-fixed": "#2a1800",
          "on-error": "#690005",
          "on-secondary-container": "#daa2ff",
          "error": "#ffb4ab",
          "primary-fixed": "#cfe5ff",
          "on-tertiary-container": "#55380c",
          "surface-container-lowest": "#0d0e10",
          "error-container": "#93000a",
          "tertiary": "#ebbf87",
          "secondary-fixed-dim": "#e2b6ff",
          "secondary-container": "#672b92",
          "on-primary-fixed": "#001d33",
          "primary-fixed-dim": "#abc9ec",
          "on-tertiary": "#452b01",
          "secondary": "#e2b6ff",
          "background": "#121315",
          "surface-bright": "#38393b",
          "surface-dim": "#121315",
          "on-secondary": "#4c0677",
          "primary": "#abc9ec",
          "on-background": "#e3e2e5",
          "outline": "#8d9198",
          "on-surface": "#e3e2e5",
          "on-primary": "#11324e",
          "surface-container-high": "#292a2c",
          "tertiary-fixed-dim": "#ebbf87",
          "surface-variant": "#343537",
          "on-primary-fixed-variant": "#2b4966",
          "surface": "#121315",
          "surface-container-highest": "#343537",
          "on-surface-variant": "#c3c7ce",
          "tertiary-fixed": "#ffddb6",
          "on-secondary-fixed-variant": "#64288f",
          "surface-container-low": "#1a1c1e",
          "on-tertiary-fixed-variant": "#5f4115",
          "outline-variant": "#43474d",
          "surface-tint": "#abc9ec",
          "on-error-container": "#ffdad6"
      },
      "borderRadius": {
          "DEFAULT": "0.25rem",
          "lg": "0.5rem",
          "xl": "0.75rem",
          "full": "9999px"
      },
      "spacing": {
          "sidebar-width": "280px",
          "sidebar-collapsed": "72px",
          "gutter": "24px",
          "margin-mobile": "16px",
          "container-max": "1440px",
          "stack-gap": "12px"
      },
      "fontFamily": {
          "sans": ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
          "body-md": ["Inter", "sans-serif"],
          "headline-lg-mobile": ["Inter", "sans-serif"],
          "headline-lg": ["Inter", "sans-serif"],
          "label-sm": ["Inter", "sans-serif"],
          "headline-md": ["Inter", "sans-serif"],
          "kpi-display": ["Inter", "sans-serif"],
          "body-lg": ["Inter", "sans-serif"]
      },
      "fontSize": {
          "body-md": ["14px", { "lineHeight": "1.5", "fontWeight": "400" }],
          "headline-lg-mobile": ["26px", { "lineHeight": "1.2", "fontWeight": "500" }],
          "headline-lg": ["32px", { "lineHeight": "1.2", "letterSpacing": "-0.02em", "fontWeight": "500" }],
          "label-sm": ["12px", { "lineHeight": "1", "letterSpacing": "0.05em", "fontWeight": "500" }],
          "headline-md": ["24px", { "lineHeight": "1.3", "fontWeight": "500" }],
          "kpi-display": ["40px", { "lineHeight": "1", "letterSpacing": "-0.03em", "fontWeight": "600" }],
          "body-lg": ["16px", { "lineHeight": "1.6", "fontWeight": "400" }]
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(ellipse at center, var(--tw-gradient-stops))',
        'gradient-card': 'linear-gradient(135deg, rgba(59, 130, 246, 0.08), rgba(139, 92, 246, 0.08))',
        'gradient-accent': 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
      },
      boxShadow: {
        'glow-blue': '0 0 20px rgba(59, 130, 246, 0.15)',
        'glow-violet': '0 0 20px rgba(139, 92, 246, 0.15)',
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-out',
        'slide-up': 'slideUp 0.5s ease-out',
        'pulse-slow': 'pulse 3s ease-in-out infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      }
    }
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/container-queries')
  ],
}
