# Aura & Halo Design System: AI Training & Synthesis Guide

This guide codifies the exact architectural, typographic, motion, and layout standards developed in the **Aura** (macOS Liquid Glass) and **USD Halo** (Minimalist Warm Fintech) benchmarks. Use these rules to train and instruct AI agents generating bespoke frontends, landing pages, and standalone web applications.

---

## 1. The 5 Core Axioms of High-Craft Frontends

### Axiom 1: Atmospheric Surfaces Over Flat Gray Boxes
- **Never render dull gray `#f3f4f6` or flat white dashboards.**
- Choose an intentional atmospheric canvas:
  - **Dark Obsidian (Aura style)**: `#0c0c0c` or `#08080a` base canvas with subtle ambient radial gradients and low-opacity looping video or CSS mesh.
  - **Warm Alabaster (Halo style)**: `#F5F5F5` or `#F9F9FB` crisp background paired with high-contrast, deep luxury midnight cards (`#2B2644` or `#18181B`).
- **Liquid Glass Frosting**:
  ```css
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.7);
  ```

### Axiom 2: Kinetic Typography & Tactile Grain
- **Tight Modern Letter-Spacing**:
  - Headings (`h1`, `h2`): ALWAYS apply `letter-spacing: -0.03em` to `-0.04em` (or Tailwind `tracking-tight`).
- **Shiny Animated Gradient Headline**:
  ```css
  @keyframes shiny-headline {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
  }
  .shiny-gradient-text {
    background: linear-gradient(90deg, #ffffff 0%, #a1a1aa 25%, #3D81E3 50%, #a1a1aa 75%, #ffffff 100%);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shiny-headline 8s ease infinite;
  }
  ```
- **SVG Noise Grain Texture**:
  ```html
  <svg class="sr-only">
    <filter id="noise">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" />
      <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.35 0" />
      <feComposite in2="SourceGraphic" operator="in" result="noise" />
      <feBlend in="SourceGraphic" in2="noise" mode="multiply" />
    </filter>
  </svg>
  ```

### Axiom 3: OS-Grade Chrome & Telemetry
- **macOS Window Titlebar**:
  ```html
  <div class="h-10 px-4 bg-white/[0.04] border-b border-white/5 flex items-center justify-between">
    <div class="flex items-center gap-2">
      <span class="w-3 h-3 rounded-full bg-[#ff5f56] inline-block"></span>
      <span class="w-3 h-3 rounded-full bg-[#ffbd2e] inline-block"></span>
      <span class="w-3 h-3 rounded-full bg-[#27c93f] inline-block"></span>
    </div>
    <span class="text-xs font-medium text-white/50">App Studio Console</span>
    <span class="text-[11px] font-mono text-white/40">Active System</span>
  </div>
  ```
- **Real-Time Live Header Clock**:
  ```javascript
  function updateClock() {
    const el = document.getElementById('live-clock');
    if (el) el.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }
  setInterval(updateClock, 1000);
  ```
- **Live Reactive Telemetry Dial**:
  - Telemetry meters, adherence bars, or KPI tiles must calculate live as users toggle checkboxes or modify data, reflecting real dopamine / progress momentum.

### Axiom 4: Continuous Infinite Marquees
- Seamless `0% -> -50%` CSS animation with duplicated children for zero stutter:
  ```css
  @keyframes marquee {
    0% { transform: translateX(0%); }
    100% { transform: translateX(-50%); }
  }
  .marquee-track {
    display: flex;
    width: max-content;
    animation: marquee 22s linear infinite;
  }
  .marquee-track:hover {
    animation-play-state: paused;
  }
  ```

### Axiom 5: Local State & Micro-Interactions
- Spring-loaded checkmark toggles with sound/pulse states.
- Auto-save to `localStorage` (`localStorage.setItem('app_data', JSON.stringify(items));`).
- Pill buttons with nested circular icon chips:
  `inline-flex items-center gap-3 bg-black text-white px-7 py-2.5 rounded-full hover:bg-gray-800`

---

## 2. Integrated Codebase Profiles

The following two profiles have been added to `generators/design/directions.py`:

| Profile ID | Palette Baseline | Typography | Typical Domain |
| :--- | :--- | :--- | :--- |
| `liquid_glass_aura` | `#0c0c0c` obsidian base, `#3D81E3` electric blue, `#10B981` emerald | Inter + JetBrains Mono | Ritual OS, Productivity, Habits, High-Acuity Ops |
| `fintech_halo` | `#F5F5F5` alabaster base, `#2B2644` midnight contrast, `#000000` text | Inter / TT Norms Pro | Stablecoins, Treasury, Retainers, Billing OS |

---

## 3. How AI Synthesizers Use This Knowledge

When `generators/gemini_app_synthesizer.py` or `engine/agents/frontend_engineer.py` generates code:
1. It injects the **Aura & Halo Visual Craft Standards** into the system prompt.
2. It mandates frosted liquid-glass panels, negative letter-spacing, and macOS titlebars.
3. It enforces real interactive data with `localStorage` persistence and live recalculating KPI tiles.
4. It strictly forbids CSV spreadsheet fallbacks for non-CSV products.
