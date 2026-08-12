---
name: Lumina Nexus
colors:
  surface: '#121315'
  surface-dim: '#121315'
  surface-bright: '#38393b'
  surface-container-lowest: '#0d0e10'
  surface-container-low: '#1a1c1e'
  surface-container: '#1e2022'
  surface-container-high: '#292a2c'
  surface-container-highest: '#343537'
  on-surface: '#e3e2e5'
  on-surface-variant: '#c3c7ce'
  inverse-surface: '#e3e2e5'
  inverse-on-surface: '#2f3033'
  outline: '#8d9198'
  outline-variant: '#43474d'
  surface-tint: '#abc9ec'
  primary: '#abc9ec'
  on-primary: '#11324e'
  primary-container: '#8eaccd'
  on-primary-container: '#21405c'
  inverse-primary: '#43617f'
  secondary: '#e2b6ff'
  on-secondary: '#4c0677'
  secondary-container: '#672b92'
  on-secondary-container: '#daa2ff'
  tertiary: '#ebbf87'
  on-tertiary: '#452b01'
  tertiary-container: '#cca26d'
  on-tertiary-container: '#55380c'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#cfe5ff'
  primary-fixed-dim: '#abc9ec'
  on-primary-fixed: '#001d33'
  on-primary-fixed-variant: '#2b4966'
  secondary-fixed: '#f3daff'
  secondary-fixed-dim: '#e2b6ff'
  on-secondary-fixed: '#2f004d'
  on-secondary-fixed-variant: '#64288f'
  tertiary-fixed: '#ffddb6'
  tertiary-fixed-dim: '#ebbf87'
  on-tertiary-fixed: '#2a1800'
  on-tertiary-fixed-variant: '#5f4115'
  background: '#121315'
  on-background: '#e3e2e5'
  surface-variant: '#343537'
typography:
  headline-lg:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '500'
    lineHeight: '1.2'
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '500'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: '1.5'
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: '1'
    letterSpacing: 0.05em
  kpi-display:
    fontFamily: Inter
    fontSize: 40px
    fontWeight: '600'
    lineHeight: '1'
    letterSpacing: -0.03em
  headline-lg-mobile:
    fontFamily: Inter
    fontSize: 26px
    fontWeight: '500'
    lineHeight: '1.2'
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  container-max: 1440px
  sidebar-width: 280px
  sidebar-collapsed: 72px
  gutter: 24px
  margin-mobile: 16px
  stack-gap: 12px
---

## Brand & Style

The design system is an enterprise-grade, premium framework tailored for high-level data synthesis and AI-driven workflows. It targets sophisticated professional users who require clarity within complexity. 

The aesthetic is a fusion of **Minimalism** and **Glassmorphism**, characterized by a "Deep Space" environment where content floats on distinct layers of shadow and light. The emotional response is one of calm, effortless intelligence. Visual interest is generated through iridescent "Intelligence Glows"—subtle gradients that signal active AI processes—contrasting against a rigorous, utilitarian grid.

## Colors

This design system utilizes a sophisticated dark-mode palette to reduce ocular strain and emphasize content. 

- **Primary Surface**: `#131314` serves as the foundation.
- **Elevated Surfaces**: `#1E1E20` is used for cards, sidebars, and floating panels.
- **Accents**: The signature iridescent gradient blends soft blue, purple, magenta, and cyan. This should be used sparingly for primary actions, active navigation states, and subtle glowing borders around focused AI inputs.
- **Status Colors**: Success and Error states use muted, desaturated tones (Muted Green and Soft Red) to maintain the premium, low-vibrancy aesthetic.

## Typography

The system relies on a strictly uniform implementation of **Inter** (as a high-fidelity alternative to Google Sans) to ensure maximum legibility and a clean, systematic appearance.

- **Headers**: Use Medium (500) weight for all section titles and page headers.
- **Body**: Use Regular (400) weight for standard text to maintain breathability.
- **KPIs**: Use SemiBold (600) for large numerical displays to project authority.
- **Anti-aliasing**: Ensure `-webkit-font-smoothing: antialiased` is applied across the entire UI to preserve the premium feel on dark backgrounds.

## Layout & Spacing

The layout philosophy emphasizes expansive whitespace and a logical hierarchy of information.

- **Grid**: Use a 12-column fluid grid for the main content area with 24px gutters.
- **Sidebar**: A collapsible left sidebar is mandatory. When expanded, it occupies 280px; when collapsed, it reduces to a 72px icon-only bar.
- **Rhythm**: Use an 8px base spacing system. Component internal padding should default to 16px or 24px to ensure a "breathable" feel.
- **Reflow**: On tablet devices, the sidebar should transition to a hidden drawer. On mobile, margins reduce to 16px and stack all grid columns vertically.

## Elevation & Depth

This design system uses **Tonal Layering** combined with **Glassmorphism** to establish hierarchy.

- **Base**: The lowest layer is the background (`#131314`).
- **Surface**: Cards and panels (`#1E1E20`) sit directly on the base.
- **Overlays**: Modals, tooltips, and side-panels utilize a backdrop filter (`blur: 20px`) and a semi-transparent background (`rgba(30, 30, 32, 0.8)`).
- **Borders**: Instead of heavy shadows, use a 1px solid border of `rgba(255, 255, 255, 0.05)` to define edges.
- **Glows**: For the highest level of importance (AI responses or primary CTAs), apply a subtle back-glow using the primary iridescent gradient with a 40px blur at 10% opacity.

## Shapes

The shape language is sophisticated and friendly, balancing the austerity of the dark theme.

- **Cards**: Use a radius of 24px for large dashboard containers and 16px for smaller widgets.
- **Buttons & Inputs**: These are strictly **Pill-shaped** (fully rounded) to contrast against the rectangular grid.
- **Interactive States**: Selection indicators should use rounded corners that match their parent container's inner radius.

## Components

- **Primary Buttons**: Pill-shaped with the iridescent gradient background and white text.
- **Secondary Buttons**: Pill-shaped with a 1px subtle white border and transparent background.
- **Input Fields**: Pill-shaped with a subtle `rgba(255,255,255,0.05)` fill. On focus, the border transitions to a faint gradient glow.
- **KPI Cards**: Feature `kpi-display` typography for the metric, accompanied by a simplified Sparkline chart using a gradient-fill area (20% opacity of the primary accent).
- **Status Badges**: Small, pill-shaped chips. Success: Background `rgba(76, 175, 80, 0.1)`, Text: `#81C784`. Error: Background `rgba(244, 67, 54, 0.1)`, Text: `#E57373`.
- **Icons**: Thin-stroke, outlined iconography. Use icons that are optically balanced to match the weight of the Inter typeface.
- **Modals**: Centered overlays with heavy backdrop blur (Glassmorphism) and a 24px corner radius.