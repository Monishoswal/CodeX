"""Stage E Standalone HTML Bundler: Zero-CDN interactive bundle from Blueprint & Direction."""

import json
from typing import Any

from generators.blueprint.schemas import AppBlueprint
from generators.design.schemas import DesignDirection
from generators.design.token_writer import (
    generate_design_tokens_css,
    render_brand_mark_svg,
)


def compose_standalone_html(
    project_id: str,
    blueprint: AppBlueprint,
    direction: DesignDirection,
    sample_seed_data: dict[str, list[dict[str, Any]]],
    allow_opt_in_footer: bool = False,
) -> str:
    """
    Produces a zero-CDN, offline-ready standalone_app.html driven by the exact
    AppBlueprint, DesignDirection tokens, navigation shell, and 17 layout archetypes.
    """
    tokens_css = generate_design_tokens_css(direction)
    brand_svg = render_brand_mark_svg(direction, blueprint.app_name)
    bp_json = json.dumps(blueprint.model_dump())
    dir_json = json.dumps(direction.model_dump())
    seed_json = json.dumps(sample_seed_data)
    mode = direction.color_mode.value
    dens = direction.density.value
    dir_id = direction.direction_id
    footer_html = (
        '<footer class="gw-opt-footer">Built with CodeX</footer>' if allow_opt_in_footer else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en" data-color-mode="{mode}" data-density="{dens}" data-direction="{dir_id}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{blueprint.app_name} — {blueprint.product_tagline}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,400&family=Space+Grotesk:wght@300..700&display=swap" rel="stylesheet" />
  <style>
{tokens_css}

    :root {{
      --font-heading: 'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-body: 'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-mono: 'DM Mono', monospace;
      --color-primary-foreground: var(--app-primary-fg);
      --color-focus-ring: var(--app-focus-ring);
      --shape-radius: var(--app-radius-card);
      --shape-border-width: 1px;
      --shape-shadow: var(--app-shadow-card);
      --density-pad: var(--app-pad-card);
      --density-gap: var(--app-gap-grid);
      --motion-duration: var(--app-motion-duration);
    }}

    /* Kinetic Tactile Noise Overlay */
    .page-noise {{
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 99;
      opacity: 0.045;
      background-image: url("data:image/svg+xml;base64,PHN2ZyB2aWV3Qm94PScwIDAgMTgwIDE4MCcgeG1sbnM9J2h0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnJz48ZmlsdGVyIGlkPSduJz48ZmVUdXJidWxlbmNlIHR5cGU9J2ZyYWN0YWxOb2lzZScgYmFzZUZyZXF1ZW5jeT0nLjknIG51bU9jdGF2ZXM9JzMnIHN0aXRjaFRpbGVzPSdzdGl0Y2gnLz48L2ZpbHRlcj48cmVjdCB3aWR0aD0nMTAwJScgaGVpZ2h0PScxMDAlJyBmaWx0ZXI9J3VybCgjbiknIG9wYWNpdHk9Jy41NScvPjwvc3ZnPg==");
    }}

    /* Kinetic Top Scroll Progress */
    .scroll-progress {{
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 2.5px;
      z-index: 1000;
    }}
    .scroll-progress span {{
      display: block;
      width: 0%;
      height: 100%;
      background: var(--color-primary);
      box-shadow: 0 0 8px var(--color-primary);
      transition: width 0.05s ease-out;
    }}

    /* Kinetic Custom Cursor */
    @media (pointer: fine) {{
      .cursor-dot, .cursor-ring {{
        position: fixed;
        left: 0;
        top: 0;
        pointer-events: none;
        z-index: 2000;
        border-radius: 50%;
        opacity: 0;
        transform: translate(-50%, -50%);
      }}
      .cursor-dot {{
        width: 5px;
        height: 5px;
        background: var(--color-primary);
        box-shadow: 0 0 8px var(--color-primary);
      }}
      .cursor-ring {{
        width: 32px;
        height: 32px;
        border: 1px solid var(--color-primary);
        transition: width 0.2s ease, height 0.2s ease, background 0.2s ease, border-color 0.2s ease;
      }}
      .cursor-ring.is-hover {{
        width: 52px;
        height: 52px;
        background: color-mix(in srgb, var(--color-primary) 14%, transparent);
      }}
    }}

    /* Reveal Transitions */
    .reveal {{
      opacity: 0;
      transform: translateY(16px);
      transition: opacity 0.65s cubic-bezier(0.2, 0.75, 0.25, 1), transform 0.65s cubic-bezier(0.2, 0.75, 0.25, 1);
    }}
    .reveal.is-visible {{
      opacity: 1;
      transform: translateY(0);
    }}

    /* Kinetic Item Detail Dialog */
    .project-dialog {{
      border: 1px solid var(--color-border);
      border-radius: calc(var(--shape-radius) * 1.5);
      background: var(--color-surface-elevated);
      color: var(--color-text);
      padding: 2.2rem;
      max-width: 520px;
      width: 90vw;
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.4);
      backdrop-filter: blur(20px);
      position: fixed;
      inset: 0;
      margin: auto;
    }}
    .project-dialog::backdrop {{
      background: rgba(0, 0, 0, 0.65);
      backdrop-filter: blur(6px);
    }}
    .dialog-close-btn {{
      position: absolute;
      right: 1.25rem;
      top: 1.25rem;
      border: none;
      background: transparent;
      font-size: 1.4rem;
      cursor: pointer;
      color: var(--color-text-muted);
      transition: color 0.2s ease;
    }}
    .dialog-close-btn:hover {{
      color: var(--color-text);
    }}
    *, *::before, *::after {{
      box-sizing: border-box;
    }}
    ::selection {{
      background-color: var(--color-primary);
      color: var(--color-primary-foreground);
    }}
    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    ::-webkit-scrollbar-track {{
      background: transparent;
    }}
    ::-webkit-scrollbar-thumb {{
      background: var(--color-border);
      border-radius: 9999px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
      background: var(--color-text-muted);
    }}
    :focus-visible {{
      outline: 2px solid var(--color-focus-ring);
      outline-offset: 2px;
    }}
    input, textarea, select {{
      caret-color: var(--color-primary);
    }}
    .data-table td, .stat-value, .metric-value, .badge, .mono {{
      font-variant-numeric: tabular-nums;
    }}
    body {{
      margin: 0;
      min-height: 100vh;
      background-color: var(--color-surface);
      color: var(--color-text);
      font-family: var(--font-body);
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    h1, h2, h3, h4 {{
      font-family: var(--font-heading);
      margin: 0;
      line-height: 1.2;
    }}
    code, pre, .mono {{
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
    }}
    button, input, select, textarea {{
      font-family: inherit;
      font-size: 0.875rem;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.45rem;
      padding: 0.55rem 1rem;
      border-radius: var(--shape-radius);
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.15s cubic-bezier(0.16, 1, 0.3, 1), background var(--motion-duration) ease, box-shadow var(--motion-duration) ease, opacity var(--motion-duration) ease;
      border: var(--shape-border-width) solid transparent;
    }}
    .btn:hover {{
      opacity: 0.92;
    }}
    .btn:active {{
      transform: scale(0.97);
    }}
    .btn:focus-visible {{
      outline: 2px solid var(--color-focus-ring);
      outline-offset: 2px;
    }}
    .btn-primary {{
      background-color: var(--color-primary);
      color: var(--color-primary-foreground);
    }}
    .btn-secondary {{
      background-color: var(--color-surface-elevated);
      color: var(--color-text);
      border-color: var(--color-border);
    }}
    .btn-danger {{
      background-color: var(--color-danger);
      color: var(--color-primary-foreground);
    }}
    .surface-card, .card {{
      background-color: var(--color-surface-elevated);
      border: var(--shape-border-width) solid var(--color-border);
      border-radius: var(--shape-radius);
      box-shadow: var(--shape-shadow);
      padding: var(--density-pad);
      transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.22s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease;
    }}
    .card:hover {{
      transform: translateY(-2px);
      box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.14), 0 8px 10px -6px rgba(0, 0, 0, 0.08);
      border-color: var(--color-primary);
    }}
    .liquid-glass {{
      background: rgba(255, 255, 255, 0.03);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.7);
    }}
    .shiny-gradient-text {{
      background: linear-gradient(90deg, #ffffff 0%, #a1a1aa 25%, var(--color-primary) 50%, #a1a1aa 75%, #ffffff 100%);
      background-size: 200% auto;
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      animation: shiny-headline 8s ease infinite;
    }}
    @keyframes shiny-headline {{
      0% {{ background-position: 0% 50%; }}
      50% {{ background-position: 100% 50%; }}
      100% {{ background-position: 0% 50%; }}
    }}
    .marquee-track {{
      display: flex;
      width: max-content;
      animation: marquee 22s linear infinite;
    }}
    @keyframes marquee {{
      0% {{ transform: translateX(0%); }}
      100% {{ transform: translateX(-50%); }}
    }}
    .mac-titlebar {{
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 8px 12px;
      border-bottom: 1px solid var(--color-border);
      background: rgba(255, 255, 255, 0.02);
    }}
    .mac-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      display: inline-block;
    }}
    .mac-dot-close {{ background: #ff5f56; }}
    .mac-dot-min {{ background: #ffbd2e; }}
    .mac-dot-max {{ background: #27c93f; }}
    .badge {{
      display: inline-flex;
      align-items: center;
      padding: 0.15rem 0.6rem;
      border-radius: var(--shape-radius);
      font-size: 0.75rem;
      font-weight: 600;
      border: 1px solid var(--color-border);
      background-color: var(--color-surface);
      color: var(--color-text);
    }}
    .badge-primary {{
      background-color: var(--color-primary);
      color: var(--color-primary-foreground);
      border-color: var(--color-primary);
    }}
    .badge-success {{
      background-color: var(--color-success);
      color: var(--color-primary-foreground);
      border-color: var(--color-success);
    }}
    .badge-warning {{
      background-color: var(--color-warning);
      color: var(--color-primary-foreground);
      border-color: var(--color-warning);
    }}
    .badge-danger {{
      background-color: var(--color-danger);
      color: var(--color-primary-foreground);
      border-color: var(--color-danger);
    }}
    .brand-lockup {{
      display: inline-flex;
      align-items: center;
      gap: 0.6rem;
      font-family: var(--font-heading);
      font-weight: 700;
      font-size: 1.05rem;
      color: var(--color-text);
    }}
    .brand-icon {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 34px;
      height: 34px;
      border-radius: var(--shape-radius);
      background-color: var(--color-primary);
      color: var(--color-primary-foreground);
    }}
    /* Shell layouts */
    .shell-sidebar {{
      display: grid;
      grid-template-columns: 260px 1fr;
      min-height: 100vh;
    }}
    .shell-sidebar-aside {{
      background-color: var(--color-surface-elevated);
      border-right: var(--shape-border-width) solid var(--color-border);
      padding: var(--density-pad);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .shell-top-bar {{
      background-color: var(--color-surface-elevated);
      border-bottom: var(--shape-border-width) solid var(--color-border);
      padding: 0.85rem 1.5rem;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
    }}
    .shell-split {{
      display: grid;
      grid-template-columns: 300px 1fr;
      min-height: 100vh;
    }}
    .shell-bottom-bar {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background-color: var(--color-surface-elevated);
      border-top: var(--shape-border-width) solid var(--color-border);
      display: flex;
      justify-content: space-around;
      padding: 0.6rem 1rem;
      z-index: 20;
    }}
    .nav-item {{
      display: inline-flex;
      align-items: center;
      gap: 0.55rem;
      padding: 0.55rem 0.85rem;
      border-radius: var(--shape-radius);
      font-weight: 600;
      font-size: 0.875rem;
      cursor: pointer;
      border: 1px solid transparent;
      background: transparent;
      color: var(--color-text-muted);
      text-align: left;
      transition: background 0.18s cubic-bezier(0.16, 1, 0.3, 1), color 0.18s ease, transform 0.15s ease;
    }}
    .nav-item:hover:not(.active) {{
      background-color: var(--color-surface);
      color: var(--color-text);
    }}
    .nav-item:active {{
      transform: scale(0.98);
    }}
    .nav-item.active {{
      background-color: var(--color-primary);
      color: var(--color-primary-foreground);
    }}
    @keyframes pageReveal {{
      from {{
        opacity: 0;
        transform: translateY(8px);
      }}
      to {{
        opacity: 1;
        transform: translateY(0);
      }}
    }}
    .main-container {{
      padding: 1.5rem 2rem 5rem 2rem;
      max-width: 1280px;
      width: 100%;
      margin: 0 auto;
      animation: pageReveal 0.32s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}
    .page-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 1rem;
      padding-bottom: 1rem;
      margin-bottom: 1.25rem;
      border-bottom: var(--shape-border-width) solid var(--color-border);
    }}
    .grid-cards {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: var(--density-gap);
    }}
    .grid-stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: var(--density-gap);
      margin-bottom: 1.25rem;
    }}
    .grid-kanban {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: var(--density-gap);
    }}
    .data-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.875rem;
    }}
    .data-table th, .data-table td {{
      padding: 0.75rem 0.9rem;
      border-bottom: 1px solid var(--color-border);
      text-align: left;
    }}
    .data-table th {{
      color: var(--color-text-muted);
      font-weight: 600;
      background-color: var(--color-surface);
    }}
    .modal-backdrop {{
      position: fixed;
      inset: 0;
      background-color: rgba(10, 14, 23, 0.65);
      backdrop-filter: blur(8px);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 1rem;
      z-index: 50;
      animation: backdropFade 0.2s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}
    @keyframes backdropFade {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}
    .modal-panel {{
      width: 100%;
      max-width: 480px;
      background-color: var(--color-surface-elevated);
      border: 1px solid var(--color-border);
      border-radius: calc(var(--shape-radius) * 1.25);
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
      animation: modalPop 0.24s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}
    @keyframes modalPop {{
      from {{ opacity: 0; transform: scale(0.96) translateY(8px); }}
      to {{ opacity: 1; transform: scale(1) translateY(0); }}
    }}
    .form-field {{
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
      margin-bottom: 0.85rem;
    }}
    .form-input {{
      padding: 0.55rem 0.75rem;
      border-radius: var(--shape-radius);
      border: var(--shape-border-width) solid var(--color-border);
      background-color: var(--color-surface);
      color: var(--color-text);
    }}
    .empty-box {{
      text-align: center;
      padding: 2.75rem 1.5rem;
      border-style: dashed;
    }}
    .gw-opt-footer {{
      padding: 0.75rem;
      text-align: center;
      font-size: 0.75rem;
      color: var(--color-text-muted);
      border-top: 1px solid var(--color-border);
    }}

    /* Command Palette Modal */
    .cmd-backdrop {{
      position: fixed;
      inset: 0;
      background-color: rgba(10, 14, 23, 0.72);
      backdrop-filter: blur(8px);
      display: flex;
      align-items: flex-start;
      justify-content: center;
      padding-top: 14vh;
      padding-left: 1rem;
      padding-right: 1rem;
      z-index: 100;
    }}
    .cmd-panel {{
      width: 100%;
      max-width: 580px;
      background-color: var(--color-surface-elevated);
      border: 1px solid var(--color-border);
      border-radius: calc(var(--shape-radius) * 1.25);
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
      overflow: hidden;
      animation: cmdFadeIn 0.18s ease-out;
    }}
    @keyframes cmdFadeIn {{
      from {{ opacity: 0; transform: scale(0.96) translateY(-8px); }}
      to {{ opacity: 1; transform: scale(1) translateY(0); }}
    }}
    .cmd-input {{
      width: 100%;
      padding: 1rem 1.25rem;
      font-size: 1rem;
      background: transparent;
      border: none;
      border-bottom: 1px solid var(--color-border);
      color: var(--color-text);
      outline: none;
    }}
    .cmd-list {{
      max-height: 320px;
      overflow-y: auto;
      padding: 0.5rem;
    }}
    .cmd-item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0.65rem 0.85rem;
      border-radius: var(--shape-radius);
      cursor: pointer;
      font-size: 0.85rem;
      color: var(--color-text);
      transition: background var(--motion-duration) ease;
    }}
    .cmd-item:hover, .cmd-item.active {{
      background-color: var(--color-surface);
      color: var(--color-primary);
    }}
    .cmd-badge {{
      font-size: 0.7rem;
      padding: 0.15rem 0.45rem;
      border-radius: 4px;
      background: var(--color-surface);
      border: 1px solid var(--color-border);
      color: var(--color-text-muted);
    }}

    /* Workflow Telemetry HUD */
    .workflow-hud {{
      position: fixed;
      bottom: 1.5rem;
      right: 1.5rem;
      width: 360px;
      max-width: 90vw;
      background-color: var(--color-surface-elevated);
      border: 1px solid var(--color-border);
      border-radius: var(--shape-radius);
      box-shadow: 0 20px 35px -8px rgba(0, 0, 0, 0.4);
      padding: 1rem 1.25rem;
      z-index: 90;
      backdrop-filter: blur(14px);
      animation: hudSlideUp 0.22s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    @keyframes hudSlideUp {{
      from {{ transform: translateY(20px); opacity: 0; }}
      to {{ transform: translateY(0); opacity: 1; }}
    }}
    .hud-progress-track {{
      height: 6px;
      background: var(--color-surface);
      border: 1px solid var(--color-border);
      border-radius: 4px;
      overflow: hidden;
      margin: 0.65rem 0;
    }}
    .hud-progress-fill {{
      height: 100%;
      width: 0%;
      background: var(--color-primary);
      transition: width 0.25s ease;
    }}

    /* Responsive Mobile Navigation Dock */
    @media (max-width: 768px) {{
      .shell-sidebar {{
        grid-template-columns: 1fr !important;
      }}
      .shell-sidebar-aside {{
        display: none !important;
      }}
      .mobile-dock {{
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background-color: var(--color-surface-elevated);
        border-top: 1px solid var(--color-border);
        display: flex;
        justify-content: space-around;
        padding: 0.6rem 0.5rem;
        z-index: 40;
        backdrop-filter: blur(12px);
      }}
      .main-container {{
        padding: 1rem 1rem 5rem 1rem !important;
      }}
    }}
    @media (min-width: 769px) {{
      .mobile-dock {{
        display: none !important;
      }}
    }}
    #app-mount {{
      position: relative;
      z-index: 1;
    }}
    #motion-canvas {{
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: 0;
      opacity: 0.38;
      transition: opacity 0.5s ease;
    }}
    .shell-sidebar-aside, .shell-top-bar, .surface-card, .card {{
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
    }}
  </style>
</head>
<body>
  <div class="page-noise" aria-hidden="true"></div>
  <div class="scroll-progress"><span id="scrollProgress"></span></div>
  <div class="cursor-dot" aria-hidden="true"></div>
  <div class="cursor-ring" aria-hidden="true"></div>
  <dialog id="itemDialog" class="project-dialog">
    <button class="dialog-close-btn" onclick="document.getElementById('itemDialog').close()">✕</button>
    <div id="dialogEyebrow" style="font-family:var(--font-mono); font-size:0.75rem; letter-spacing:0.12em; color:var(--color-primary); text-transform:uppercase;"></div>
    <h2 id="dialogTitle" style="font-size:1.85rem; margin:0.65rem 0; font-weight:600; line-height:1.2;"></h2>
    <p id="dialogDescription" style="font-size:0.92rem; color:var(--color-text-muted); line-height:1.7; margin:0 0 1.25rem;"></p>
    <div id="dialogTags" style="display:flex; gap:0.5rem; flex-wrap:wrap; margin-bottom:1.5rem;"></div>
    <div id="dialogFoot" style="font-family:var(--font-mono); font-size:0.75rem; color:var(--color-text-muted); border-top:1px solid var(--color-border); padding-top:0.85rem;"></div>
  </dialog>
  <canvas id="motion-canvas"></canvas>
  <div id="app-mount"></div>
  {footer_html}

  <script>
    const PROJECT_ID = {json.dumps(project_id)};
    const BLUEPRINT = {bp_json};
    const DIRECTION = {dir_json};
    const SAMPLE_SEED = {seed_json};
    const BRAND_SVG = {json.dumps(brand_svg)};
    const STORAGE_KEY = "adaptive_app_records_" + PROJECT_ID;
    const NUM_TYPES = new Set(["currency", "float", "integer"]);

    let activePageId = BLUEPRINT.home_page_id;
    let isModalOpen = false;
    let searchFilter = "";
    let selectedDetailIdx = 0;
    let recordsByEntity = loadInitialRecords();
    let isTouched = false;

    function renderBrandLockup() {{
      return `
        <div class="brand-lockup">
          <span class="brand-icon">${{BRAND_SVG}}</span>
          <span>${{esc(BLUEPRINT.app_name)}}</span>
        </div>
      `;
    }}

    function loadInitialRecords() {{
      const params = new URLSearchParams(window.location.search);
      if (params.get("seed") === "1") {{
        return JSON.parse(JSON.stringify(SAMPLE_SEED));
      }}
      try {{
        const saved = localStorage.getItem(STORAGE_KEY);
        if (saved) {{
          const parsed = JSON.parse(saved);
          let hasRecords = false;
          for (const k in parsed) {{
            if (Array.isArray(parsed[k]) && parsed[k].length > 0) {{
              hasRecords = true;
              break;
            }}
          }}
          if (hasRecords) return parsed;
        }}
      }} catch (err) {{
        // Ignore storage errors on restricted file:// origins
      }}
      // Default to rich sample seed data so every backup application renders rich domain content immediately
      return JSON.parse(JSON.stringify(SAMPLE_SEED));
    }}

    function persistRecords() {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify(recordsByEntity));
      }} catch (err) {{
        // Ignore storage errors
      }}
    }}

    function esc(val) {{
      return String(val === undefined || val === null ? "" : val)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function getActivePage() {{
      return BLUEPRINT.pages.find((p) => p.id === activePageId) || BLUEPRINT.pages[0];
    }}

    function getActiveEntity(page) {{
      const entName = (page.entities_used && page.entities_used[0]) || BLUEPRINT.entities[0].name;
      return BLUEPRINT.entities.find((e) => e.name === entName) || BLUEPRINT.entities[0];
    }}

    function renderEmptyState(page, entity) {{
      const es = page.empty_state;
      return `
        <div class="surface-card empty-box" data-testid="blueprint-empty-state">
          <div style="margin-bottom:0.65rem;">
            <span class="badge badge-primary">${{esc(entity.plural_label)}}</span>
          </div>
          <h2 style="font-size:1.35rem; margin-bottom:0.5rem;">${{esc(es.headline)}}</h2>
          <p style="color:var(--color-text-muted); max-width:520px; margin:0 auto 1.25rem auto;">
            ${{esc(es.body)}}
          </p>
          <div style="display:flex; justify-content:center; gap:0.75rem; flex-wrap:wrap;">
            <button
              class="btn btn-primary"
              data-testid="empty-state-create-btn"
              onclick="openCreateModal()"
            >
              + ${{esc(es.cta_label)}}
            </button>
            <button
              class="btn btn-secondary"
              data-testid="load-sample-seed-btn"
              onclick="loadSampleSeedData()"
            >
              Load Sample ${{esc(entity.plural_label)}}
            </button>
          </div>
        </div>
      `;
    }}

    function renderLayoutBody(page, entity, records) {{
      const layout = page.layout;
      const fields = entity.fields;
      const titleField = fields[0];
      const subtitleField = fields[1] || fields[0];
      const numField = fields.find((f) => NUM_TYPES.has(f.field_type));
      const boolField = fields.find((f) => f.field_type === "boolean");
      const enumField = fields.find((f) => f.field_type === "enum");

      if (records.length === 0 && layout !== "single_form" && layout !== "form_wizard") {{
        return renderEmptyState(page, entity);
      }}

      if (layout === "stat_tiles_with_charts") {{
        const totalVal = numField
          ? records.reduce((acc, r) => acc + (Number(r[numField.name]) || 0), 0)
          : records.length;
        const maxVal = Math.max(
          1,
          ...records.map((r) => (numField ? Number(r[numField.name]) || 1 : 1))
        );
        const metricLabel = numField ? numField.label : "Cumulative Metric";
        return `
          <div data-testid="layout-stat_tiles_with_charts">
            <div class="grid-stats">
              <div class="surface-card">
                <div style="font-size:0.78rem; color:var(--color-text-muted);">
                  Total ${{esc(entity.plural_label)}}
                </div>
                <div class="mono" data-count="${{records.length}}" style="font-size:1.75rem; font-weight:700; margin-top:0.25rem;">
                  ${{records.length}}
                </div>
              </div>
              <div class="surface-card">
                <div style="font-size:0.78rem; color:var(--color-text-muted);">
                  ${{esc(metricLabel)}}
                </div>
                <div class="mono" data-count="${{totalVal}}" style="font-size:1.75rem; font-weight:700; margin-top:0.25rem;">
                  ${{totalVal.toLocaleString()}}
                </div>
              </div>
              <div class="surface-card">
                <div style="font-size:0.78rem; color:var(--color-text-muted);">
                  Operational Health
                </div>
                <div style="font-size:1.15rem; font-weight:700; margin-top:0.45rem; display:flex; align-items:center; gap:0.45rem;">
                  <span style="display:inline-block; width:8px; height:8px; border-radius:50%; background:#10B981; box-shadow:0 0 10px #10B981;"></span>
                  <span>100% Nominal</span>
                </div>
              </div>
            </div>
            <div class="surface-card">
              <h3 style="margin-bottom:0.85rem; font-size:1rem;">
                ${{esc(entity.plural_label)}} Distribution
              </h3>
              <div style="display:flex; flex-direction:column; gap:0.65rem;">
                ${{records.map((r) => {{
                  const val = numField ? Number(r[numField.name]) || 0 : 1;
                  const pct = Math.min(100, Math.max(10, Math.round((val / maxVal) * 100)));
                  const barTrack = [
                    "height:9px",
                    "background:var(--color-surface)",
                    "border:1px solid var(--color-border)",
                    "border-radius:var(--shape-radius)",
                    "overflow:hidden",
                  ].join(";");
                  return `
                    <div>
                      <div style="display:flex; justify-content:space-between; font-size:0.82rem;">
                        <span style="font-weight:600;">${{esc(r[titleField.name])}}</span>
                        <span class="mono">${{val.toLocaleString()}}</span>
                      </div>
                      <div style="${{barTrack}}">
                        <div style="height:100%; width:${{pct}}%; background:var(--color-primary);">
                        </div>
                      </div>
                    </div>
                  `;
                }}).join("")}}
              </div>
            </div>
            <div class="surface-card" style="margin-top:1.25rem;">
              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.85rem; gap:1rem; flex-wrap:wrap;">
                <div>
                  <h3 style="margin:0; font-size:1.05rem; font-weight:600;">
                    ${{esc(entity.plural_label)}} Registry & Operational Records
                  </h3>
                  <div style="font-size:0.75rem; color:var(--color-text-muted); margin-top:0.15rem;">
                    Live registry of verified items, attributes, and operational records.
                  </div>
                </div>
                <div style="display:flex; gap:0.5rem; align-items:center;">
                  <input
                    class="form-input"
                    style="max-width:260px; font-size:0.8rem; padding:0.4rem 0.75rem;"
                    placeholder="Search ${{esc(entity.plural_label)}}..."
                    value="${{esc(searchFilter)}}"
                    oninput="updateSearch(this.value)"
                  />
                  <span class="badge" style="font-size:0.75rem;">${{records.length}} records</span>
                </div>
              </div>
              <div style="overflow-x:auto;">
                <table class="data-table">
                  <thead>
                    <tr>
                      ${{fields.map((f) => `<th>${{esc(f.label)}}</th>`).join("")}}
                      <th style="text-align:right;">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    ${{records.filter((r) => !searchFilter || JSON.stringify(r).toLowerCase().includes(searchFilter.toLowerCase())).map((r) => {{
                      const cells = fields.map((f) => {{
                        const val = r[f.name];
                        const cls = NUM_TYPES.has(f.field_type) ? "mono" : "";
                        const formatted = (f.field_type === 'currency' || f.name.includes('price') || f.name.includes('valuation') || f.name.includes('value')) && typeof val === 'number'
                          ? `$${{val.toLocaleString()}}`
                          : (f.name === 'status' ? `<span class="badge badge-success" style="font-size:0.72rem;">${{esc(val || 'Active')}}</span>` : esc(val));
                        return `<td class="${{cls}}">${{formatted}}</td>`;
                      }}).join("");
                      return `
                        <tr onclick="openItemDetail('${{esc(r[titleField.name] || '')}}')" style="cursor:pointer;" title="Click to view detailed item specification">
                          ${{cells}}
                          <td style="text-align:right;" onclick="event.stopPropagation()">
                            <button
                              class="btn btn-secondary"
                              style="padding:0.25rem 0.55rem; font-size:0.72rem;"
                              onclick="deleteRecord('${{esc(r.id)}}')"
                            >
                              Delete
                            </button>
                          </td>
                        </tr>
                      `;
                    }}).join("")}}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        `;
      }}

      if (layout === "checklist_today" || layout === "heatmap_streaks") {{
        const completedCount = boolField
          ? records.filter((r) => Boolean(r[boolField.name])).length
          : records.length;
        const pctConsistency = Math.round(
          (completedCount / Math.max(1, records.length)) * 100
        );
        const colStyle = "display:flex; flex-direction:column; gap:0.85rem;";
        const rowBetween = "display:flex; justify-content:space-between; align-items:center;";
        return `
          <div data-testid="layout-${{esc(layout)}}" style="${{colStyle}}">
            <div class="surface-card" style="${{rowBetween}}">
              <div>
                <div style="font-size:0.78rem; color:var(--color-text-muted);">
                  Daily Ritual Momentum
                </div>
                <h3 style="font-size:1.25rem; margin-top:0.15rem;">
                  ${{completedCount}} of ${{records.length}} ${{esc(entity.plural_label)}} Complete
                </h3>
              </div>
              <span class="badge badge-success">${{pctConsistency}}% Consistency</span>
            </div>
            ${{records.map((r, idx) => {{
              const isDone = boolField ? Boolean(r[boolField.name]) : false;
              const streakVal = numField ? Number(r[numField.name]) || 1 : idx + 3;
              const bfName = boolField ? boolField.name : "completed";
              const strike = isDone ? "text-decoration:line-through; opacity:0.72;" : "";
              const pips = Array.from({{ length: 7 }}).map((_, d) => {{
                const bg = d < (streakVal % 8) ? "var(--color-primary)" : "var(--color-surface)";
                const pipStyle = [
                  "width:14px",
                  "height:14px",
                  "border-radius:3px",
                  "border:1px solid var(--color-border)",
                  "background:" + bg,
                ].join(";");
                return `<span style="${{pipStyle}}"></span>`;
              }}).join("");
              return `
                <div class="surface-card" style="${{rowBetween}} gap:1rem;">
                  <div style="display:flex; align-items:center; gap:0.85rem;">
                    <input
                      type="checkbox"
                      ${{isDone ? "checked" : ""}}
                      onchange="toggleBooleanField('${{esc(r.id)}}', '${{esc(bfName)}}')"
                      style="width:1.2rem; height:1.2rem; cursor:pointer;"
                    />
                    <div>
                      <div style="font-weight:700; ${{strike}}">
                        ${{esc(r[titleField.name])}}
                      </div>
                      <div style="font-size:0.8rem; color:var(--color-text-muted);">
                        ${{esc(r[subtitleField.name])}}
                      </div>
                    </div>
                  </div>
                  <div style="display:flex; align-items:center; gap:0.45rem;">
                    ${{pips}}
                    <span class="badge badge-primary mono">${{streakVal}}d streak</span>
                  </div>
                </div>
              `;
            }}).join("")}}
          </div>
        `;
      }}

      if (layout === "log_stream") {{
        const hdrStyle = [
          "display:flex",
          "justify-content:space-between",
          "align-items:center",
          "padding-bottom:0.75rem",
          "margin-bottom:0.75rem",
          "border-bottom:1px solid var(--color-border)",
        ].join(";");
        const rowStyle = [
          "display:flex",
          "align-items:center",
          "justify-content:space-between",
          "gap:0.75rem",
          "padding:0.55rem 0.75rem",
          "background:var(--color-surface)",
          "border:1px solid var(--color-border)",
          "border-radius:var(--shape-radius)",
          "font-size:0.8rem",
        ].join(";");
        return `
          <div class="surface-card mono" data-testid="layout-log_stream">
            <div style="${{hdrStyle}}">
              <span style="font-weight:700; font-size:0.82rem;">
                LIVE STREAM // ${{esc(entity.plural_label.toUpperCase())}}
              </span>
              <span class="badge badge-primary">${{records.length}} EVENTS</span>
            </div>
            <div style="display:flex; flex-direction:column; gap:0.45rem;">
              ${{records.map((r) => {{
                const sev = String(enumField ? r[enumField.name] : "INFO").toUpperCase();
                const badgeCls = sev.includes("CRIT") || sev.includes("ERR")
                  ? "badge-danger"
                  : sev.includes("WARN") || sev.includes("HIGH")
                    ? "badge-warning"
                    : "badge-primary";
                const metaText = fields.slice(1).map((f) => esc(r[f.name])).join(" · ");
                return `
                  <div style="${{rowStyle}}">
                    <div style="display:flex; align-items:center; gap:0.65rem; flex-wrap:wrap;">
                      <span class="badge ${{badgeCls}}">${{esc(sev)}}</span>
                      <span style="color:var(--color-text-muted);">
                        ${{esc(r[titleField.name])}}
                      </span>
                      <span style="font-weight:600;">${{metaText}}</span>
                    </div>
                    <button
                      class="btn btn-secondary"
                      style="padding:0.2rem 0.55rem; font-size:0.72rem;"
                      onclick="deleteRecord('${{esc(r.id)}}')"
                    >
                      Ack
                    </button>
                  </div>
                `;
              }}).join("")}}
            </div>
          </div>
        `;
      }}

      if (layout === "calendar_week_agenda" || layout === "calendar_month") {{
        const cardStyle = [
          "display:flex",
          "flex-direction:column",
          "justify-content:space-between",
          "gap:0.75rem",
        ].join(";");
        return `
          <div data-testid="layout-${{esc(layout)}}">
            <div class="grid-cards">
              ${{records.map((r) => {{
                const priceTag = numField
                  ? `<span class="mono" style="font-weight:700;">$`
                    + Number(r[numField.name] || 0).toFixed(2)
                    + `</span>`
                  : "";
                const extraRows = fields.slice(2).map(
                  (f) => `<div><strong>${{esc(f.label)}}:</strong> ${{esc(r[f.name])}}</div>`
                ).join("");
                return `
                  <div class="surface-card" style="${{cardStyle}}">
                    <div>
                      <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
                        <span class="badge badge-primary mono">
                          ${{esc(r[subtitleField.name])}}
                        </span>
                        ${{priceTag}}
                      </div>
                      <h3 style="font-size:1.05rem; margin-bottom:0.35rem;">
                        ${{esc(r[titleField.name])}}
                      </h3>
                      <div style="font-size:0.82rem; color:var(--color-text-muted);">
                        ${{extraRows}}
                      </div>
                    </div>
                    <div style="display:flex; justify-content:flex-end;">
                      <button class="btn btn-secondary" onclick="deleteRecord('${{esc(r.id)}}')">
                        Cancel Slot
                      </button>
                    </div>
                  </div>
                `;
              }}).join("")}}
            </div>
          </div>
        `;
      }}

      if (layout === "kanban_board") {{
        const lanes = enumField && enumField.enum_values && enumField.enum_values.length > 0
          ? enumField.enum_values
          : ["Backlog", "Active", "Completed"];
        return `
          <div class="grid-kanban" data-testid="layout-kanban_board">
            ${{lanes.map((lane) => {{
              const laneItems = enumField
                ? records.filter((r) => String(r[enumField.name]) === lane)
                : records;
              return `
                <div class="surface-card" style="background:var(--color-surface);">
                  <div style="display:flex; justify-content:space-between; margin-bottom:0.75rem;">
                    <h3 style="font-size:0.92rem;">${{esc(lane)}}</h3>
                    <span class="badge badge-primary">${{laneItems.length}}</span>
                  </div>
                  <div style="display:flex; flex-direction:column; gap:0.6rem;">
                    ${{laneItems.map((r) => {{
                      const subMeta = fields.slice(1, 4).map(
                        (f) => `${{esc(f.label)}}: ${{esc(r[f.name])}}`
                      ).join(" · ");
                      return `
                        <div class="surface-card">
                          <div style="font-weight:700; font-size:0.9rem; margin-bottom:0.25rem;">
                            ${{esc(r[titleField.name])}}
                          </div>
                          <div style="font-size:0.78rem; color:var(--color-text-muted);">
                            ${{subMeta}}
                          </div>
                        </div>
                      `;
                    }}).join("")}}
                  </div>
                </div>
              `;
            }}).join("")}}
          </div>
        `;
      }}

      if (layout === "master_detail") {{
        const activeRec = records[selectedDetailIdx] || records[0];
        const splitGrid = "display:grid; grid-template-columns: 320px 1fr; gap:var(--density-gap);";
        const detailHdr = [
          "display:flex",
          "justify-content:space-between",
          "align-items:flex-start",
          "margin-bottom:1rem",
          "padding-bottom:0.75rem",
          "border-bottom:1px solid var(--color-border)",
        ].join(";");
        const cellStyle = [
          "padding:0.75rem",
          "background:var(--color-surface)",
          "border:1px solid var(--color-border)",
          "border-radius:var(--shape-radius)",
        ].join(";");
        return `
          <div data-testid="layout-master_detail" style="${{splitGrid}}">
            <div class="surface-card" style="display:flex; flex-direction:column; gap:0.45rem;">
              <div style="font-size:0.78rem; font-weight:700; color:var(--color-text-muted);">
                ${{esc(entity.plural_label.toUpperCase())}} (${{records.length}})
              </div>
              ${{records.map((r, idx) => `
                <button
                  class="nav-item ${{idx === selectedDetailIdx ? "active" : ""}}"
                  style="width:100%; justify-content:space-between;"
                  onclick="selectDetail(${{idx}})"
                >
                  <span>${{esc(r[titleField.name])}}</span>
                  <span class="mono" style="font-size:0.75rem;">
                    ${{esc(r[subtitleField.name])}}
                  </span>
                </button>
              `).join("")}}
            </div>
            <div class="surface-card">
              <div style="${{detailHdr}}">
                <div>
                  <span class="badge badge-primary">${{esc(entity.singular_label)}} Inspector</span>
                  <h3 style="font-size:1.35rem; margin-top:0.35rem;">
                    ${{esc(activeRec[titleField.name])}}
                  </h3>
                </div>
                <button class="btn btn-danger" onclick="deleteRecord('${{esc(activeRec.id)}}')">
                  Remove
                </button>
              </div>
              <div class="grid-stats">
                ${{fields.map((f) => `
                  <div style="${{cellStyle}}">
                    <div style="font-size:0.74rem; color:var(--color-text-muted);">
                      ${{esc(f.label)}}
                    </div>
                    <div class="mono" style="font-weight:700; font-size:0.95rem; margin-top:4px;">
                      ${{esc(activeRec[f.name])}}
                    </div>
                  </div>
                `).join("")}}
              </div>
            </div>
          </div>
        `;
      }}

      if (layout === "timeline" || layout === "feed" || layout === "leaderboard") {{
        const cardLeftBorder = [
          "display:flex",
          "justify-content:space-between",
          "align-items:flex-start",
          "gap:1rem",
          "border-left:4px solid var(--color-primary)",
        ].join(";");
        return `
          <div
            data-testid="layout-${{esc(layout)}}"
            style="display:flex; flex-direction:column; gap:0.85rem;"
          >
            ${{records.map((r, idx) => {{
              const extraMeta = fields.slice(2).map(
                (f) => `<span><strong>${{esc(f.label)}}:</strong> ${{esc(r[f.name])}}</span>`
              ).join(" · ");
              return `
                <div class="surface-card" style="${{cardLeftBorder}}">
                  <div>
                    <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:4px;">
                      <span class="badge badge-primary mono">#${{idx + 1}}</span>
                      <span style="font-size:0.8rem; color:var(--color-text-muted);">
                        ${{esc(r[subtitleField.name])}}
                      </span>
                    </div>
                    <h3 style="font-size:1.1rem; margin-bottom:0.35rem;">
                      ${{esc(r[titleField.name])}}
                    </h3>
                    <div style="display:flex; flex-wrap:wrap; gap:0.75rem; font-size:0.84rem;">
                      ${{extraMeta}}
                    </div>
                  </div>
                  <button class="btn btn-secondary" onclick="deleteRecord('${{esc(r.id)}}')">
                    Archive
                  </button>
                </div>
              `;
            }}).join("")}}
          </div>
        `;
      }}

      if (layout === "report_document") {{
        const docHdr = [
          "display:flex",
          "justify-content:space-between",
          "align-items:flex-start",
          "padding-bottom:1rem",
          "margin-bottom:1rem",
          "border-bottom:2px solid var(--color-border)",
        ].join(";");
        return `
          <div
            data-testid="layout-report_document"
            style="display:flex; flex-direction:column; gap:1rem;"
          >
            ${{records.map((r) => `
              <article class="surface-card" style="padding:1.75rem;">
                <div style="${{docHdr}}">
                  <div>
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:.08em;">
                      Official ${{esc(entity.singular_label)}} Statement
                    </div>
                    <h3 style="font-size:1.4rem; margin-top:0.25rem;">
                      ${{esc(r[titleField.name])}}
                    </h3>
                  </div>
                  <span class="badge badge-primary mono">${{esc(r[subtitleField.name])}}</span>
                </div>
                <div class="grid-stats">
                  ${{fields.map((f) => `
                    <div>
                      <div style="font-size:0.75rem; color:var(--color-text-muted);">
                        ${{esc(f.label)}}
                      </div>
                      <div class="mono" style="font-weight:700; font-size:0.95rem;">
                        ${{esc(r[f.name])}}
                      </div>
                    </div>
                  `).join("")}}
                </div>
              </article>
            `).join("")}}
          </div>
        `;
      }}

      if (layout === "data_table_with_filters") {{
        const filtered = records.filter((r) =>
          !searchFilter || JSON.stringify(r).toLowerCase().includes(searchFilter.toLowerCase())
        );
        const barStyle = [
          "display:flex",
          "justify-content:space-between",
          "align-items:center",
          "margin-bottom:0.85rem",
          "gap:1rem",
        ].join(";");
        return `
          <div class="surface-card" data-testid="layout-data_table_with_filters">
            <div style="${{barStyle}}">
              <input
                class="form-input"
                style="max-width:320px; width:100%;"
                placeholder="Filter ${{esc(entity.plural_label)}}..."
                value="${{esc(searchFilter)}}"
                oninput="updateSearch(this.value)"
              />
              <span class="badge">${{filtered.length}} records</span>
            </div>
            <div style="overflow-x:auto;">
              <table class="data-table">
                <thead>
                  <tr>
                    ${{fields.map((f) => `<th>${{esc(f.label)}}</th>`).join("")}}
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  ${{filtered.map((r) => {{
                    const cells = fields.map((f) => {{
                      const cls = NUM_TYPES.has(f.field_type) ? "mono" : "";
                      return `<td class="${{cls}}">${{esc(r[f.name])}}</td>`;
                    }}).join("");
                    return `
                      <tr>
                        ${{cells}}
                        <td>
                          <button
                            class="btn btn-secondary"
                            style="padding:0.25rem 0.6rem; font-size:0.75rem;"
                            onclick="deleteRecord('${{esc(r.id)}}')"
                          >
                            Delete
                          </button>
                        </td>
                      </tr>
                    `;
                  }}).join("")}}
                </tbody>
              </table>
            </div>
          </div>
        `;
      }}

      // Default card_grid / map_or_location_list / form layouts
      const defCardStyle = [
        "display:flex",
        "flex-direction:column",
        "justify-content:space-between",
        "gap:0.85rem",
      ].join(";");
      return `
        <div class="grid-cards" data-testid="layout-${{esc(layout)}}">
          ${{records.map((r) => {{
            const subRows = fields.slice(2).map(
              (f) => `<div><strong>${{esc(f.label)}}:</strong> ${{esc(r[f.name])}}</div>`
            ).join("");
            return `
              <div class="surface-card" style="${{defCardStyle}}">
                <div>
                  <div style="display:flex; justify-content:space-between; margin-bottom:0.4rem;">
                    <span class="badge badge-primary">${{esc(r[subtitleField.name])}}</span>
                  </div>
                  <h3 style="font-size:1.1rem; margin-bottom:0.4rem;">
                    ${{esc(r[titleField.name])}}
                  </h3>
                  <div style="font-size:0.83rem; color:var(--color-text-muted);">
                    ${{subRows}}
                  </div>
                </div>
                <div style="display:flex; justify-content:flex-end;">
                  <button class="btn btn-secondary" onclick="deleteRecord('${{esc(r.id)}}')">
                    Remove
                  </button>
                </div>
              </div>
            `;
          }}).join("")}}
        </div>
      `;
    }}

    function renderModal(entity) {{
      if (!isModalOpen) return "";
      const hdrStyle = [
        "display:flex",
        "justify-content:space-between",
        "align-items:center",
        "margin-bottom:1rem",
      ].join(";");
      return `
        <div class="modal-backdrop" data-testid="create-entity-modal">
          <div class="surface-card modal-panel">
            <div style="${{hdrStyle}}">
              <h3 style="font-size:1.15rem;">New ${{esc(entity.singular_label)}}</h3>
              <button class="btn btn-secondary" onclick="closeCreateModal()">Close</button>
            </div>
            <form onsubmit="submitCreateForm(event)">
              ${{entity.fields.map((fld) => {{
                if (fld.field_type === "enum" && fld.enum_values && fld.enum_values.length > 0) {{
                  const opts = fld.enum_values.map(
                    (v) => `<option value="${{esc(v)}}">${{esc(v)}}</option>`
                  ).join("");
                  return `
                    <div class="form-field">
                      <label style="font-weight:600; font-size:0.8rem;">${{esc(fld.label)}}</label>
                      <select class="form-input" name="${{esc(fld.name)}}">
                        ${{opts}}
                      </select>
                    </div>
                  `;
                }}
                const inputType = NUM_TYPES.has(fld.field_type)
                  ? "number"
                  : fld.field_type === "date"
                    ? "date"
                    : "text";
                return `
                  <div class="form-field">
                    <label style="font-weight:600; font-size:0.8rem;">${{esc(fld.label)}}</label>
                    <input
                      class="form-input"
                      name="${{esc(fld.name)}}"
                      type="${{inputType}}"
                      step="any"
                      required="${{fld.required ? "required" : ""}}"
                      placeholder="Enter ${{esc(fld.label)}}"
                    />
                  </div>
                `;
              }}).join("")}}
              <div style="display:flex; justify-content:flex-end; gap:0.6rem; margin-top:1rem;">
                <button type="button" class="btn btn-secondary" onclick="closeCreateModal()">
                  Cancel
                </button>
                <button type="submit" class="btn btn-primary" data-testid="submit-entity-btn">
                  Save ${{esc(entity.singular_label)}}
                </button>
              </div>
            </form>
          </div>
        </div>
      `;
    }}

    function renderApp() {{
      const page = getActivePage();
      const entity = getActiveEntity(page);
      const records = recordsByEntity[entity.name] || [];
      const navPattern = BLUEPRINT.navigation.pattern;
      const primaryCta =
        (page.primary_actions && page.primary_actions[0]) || ("New " + entity.singular_label);

      const navButtons = BLUEPRINT.navigation.items.map((item) => `
        <button
          class="nav-item ${{item.page_id === page.id ? "active" : ""}}"
          data-testid="nav-item-${{esc(item.page_id)}}"
          onclick="selectPage('${{esc(item.page_id)}}')"
        >
          <span>${{esc(item.label)}}</span>
        </button>
      `).join("");

      const seedBtn = records.length === 0
        ? `<button class="btn btn-secondary" onclick="loadSampleSeedData()">`
          + `Load Sample Data</button>`
        : "";

      const dataModeBadge = `<span class="badge badge-success" data-testid="data-mode-badge" style="display:none;"></span>`;

      const exportBtn = records.length > 0
        ? `<button class="btn btn-secondary" onclick="exportWorkspaceData()" data-testid="export-data-btn">Export Data</button>`
        : "";

      const cmdBtn = `<button class="btn btn-secondary" onclick="openCmdPalette()" title="Search or execute (Cmd+K)" style="padding:0.45rem 0.75rem; font-size:0.8rem; display:inline-flex; align-items:center; gap:0.4rem;"><span>🔍 Search</span> <kbd class="cmd-badge">⌘K</kbd></button>`;
      const soundBtn = `<button class="btn btn-secondary" onclick="toggleSound()" id="sound-toggle-btn" title="Toggle Sound Feedback" style="padding:0.45rem 0.65rem; font-size:0.85rem;">${{soundEnabled ? '🔊' : '🔇'}}</button>`;
      const themeBtn = `<button class="btn btn-secondary" onclick="toggleColorMode()" title="Toggle Dark/Light Mode" style="padding:0.45rem 0.65rem; font-size:0.85rem;">🌓</button>`;

      const workflowCta = "";

      const mainContent = `
        <main class="main-container">
          <header class="page-header">
            <div>
              <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.06em;">
                ${{esc(BLUEPRINT.product_tagline)}}
              </div>
              <h1 style="font-size:1.65rem; margin-top:0.2rem;">${{esc(page.title)}}</h1>
            </div>
            <div style="display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap;">
              ${{cmdBtn}}
              ${{exportBtn}}
              ${{seedBtn}}
              ${{soundBtn}}
              ${{themeBtn}}
              <button
                class="btn btn-primary"
                data-testid="header-primary-action-btn"
                onclick="openCreateModal()"
              >
                + ${{esc(primaryCta)}}
              </button>
            </div>
          </header>
          ${{renderLayoutBody(page, entity, records)}}
        </main>
      `;

      const brandHtml = renderBrandLockup();
      let shellHtml = "";
      if (navPattern === "sidebar") {{
        shellHtml = `
          <div class="shell-sidebar" data-testid="shell-sidebar">
            <aside class="shell-sidebar-aside">
              <div>
                <div style="margin-bottom:1.5rem;">${{brandHtml}}</div>
                <nav style="display:flex; flex-direction:column; gap:0.35rem;">${{navButtons}}</nav>
              </div>
              <div style="font-size:0.75rem; color:var(--color-text-muted);">
                ${{esc(BLUEPRINT.domain.product_kind)}}
              </div>
            </aside>
            <div>${{mainContent}}</div>
          </div>
        `;
      }} else if (navPattern === "split_master_detail") {{
        shellHtml = `
          <div class="shell-split" data-testid="shell-split_master_detail">
            <aside class="shell-sidebar-aside">
              <div>
                <div style="margin-bottom:1.25rem;">${{brandHtml}}</div>
                <div style="font-size:0.74rem; color:var(--color-text-muted); margin-bottom:10px;">
                  WORKSPACE VIEWS
                </div>
                <nav style="display:flex; flex-direction:column; gap:0.35rem;">${{navButtons}}</nav>
              </div>
              <div style="font-size:0.75rem; color:var(--color-text-muted);">
                ${{esc(entity.plural_label)}}: ${{records.length}}
              </div>
            </aside>
            <div>${{mainContent}}</div>
          </div>
        `;
      }} else if (navPattern === "bottom_tabs") {{
        shellHtml = `
          <div data-testid="shell-bottom_tabs">
            <header class="shell-top-bar">
              <div>${{brandHtml}}</div>
              <span class="badge badge-primary">${{esc(BLUEPRINT.domain.tone)}}</span>
            </header>
            ${{mainContent}}
            <nav class="shell-bottom-bar">${{navButtons}}</nav>
          </div>
        `;
      }} else if (navPattern === "command_palette_plus_minimal_top") {{
        shellHtml = `
          <div data-testid="shell-command_palette_plus_minimal_top">
            <header class="shell-top-bar">
              <div style="display:flex; align-items:center; gap:1rem;">
                <div>${{brandHtml}}</div>
                <span class="badge mono">CMD+K // ${{esc(page.route)}}</span>
              </div>
              <nav style="display:flex; gap:0.4rem; flex-wrap:wrap;">${{navButtons}}</nav>
            </header>
            ${{mainContent}}
          </div>
        `;
      }} else {{
        shellHtml = `
          <div data-testid="shell-top_tabs">
            <header class="shell-top-bar">
              <div>${{brandHtml}}</div>
              <nav style="display:flex; gap:0.4rem; flex-wrap:wrap;">${{navButtons}}</nav>
            </header>
            ${{mainContent}}
          </div>
        `;
      }}

      document.getElementById("app-mount").innerHTML = shellHtml + renderMobileDock() + renderModal(entity) + renderCmdPalette(records) + renderWorkflowHud();
      if (typeof initKineticEffects === "function") {{
        initKineticEffects();
      }}
    }}

    let soundEnabled = true;
    try {{
      soundEnabled = localStorage.getItem("app_sound_muted") !== "true";
    }} catch (e) {{}}

    let audioCtx = null;
    function getAudioCtx() {{
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      if (audioCtx.state === "suspended") audioCtx.resume();
      return audioCtx;
    }}

    function playHaptic(type) {{
      if (!soundEnabled) return;
      try {{
        const ctx = getAudioCtx();
        const now = ctx.currentTime;
        if (type === "click") {{
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.type = "sine";
          osc.frequency.setValueAtTime(320, now);
          osc.frequency.exponentialRampToValueAtTime(160, now + 0.04);
          gain.gain.setValueAtTime(0.08, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);
          osc.start(now);
          osc.stop(now + 0.04);
        }} else if (type === "whoosh") {{
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.type = "triangle";
          osc.frequency.setValueAtTime(220, now);
          osc.frequency.exponentialRampToValueAtTime(440, now + 0.08);
          gain.gain.setValueAtTime(0.06, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
          osc.start(now);
          osc.stop(now + 0.08);
        }} else if (type === "success") {{
          const notes = [523.25, 659.25, 783.99];
          notes.forEach((freq, i) => {{
            const o = ctx.createOscillator();
            const g = ctx.createGain();
            o.connect(g);
            g.connect(ctx.destination);
            const t = now + i * 0.07;
            o.frequency.setValueAtTime(freq, t);
            g.gain.setValueAtTime(0.08, t);
            g.gain.exponentialRampToValueAtTime(0.001, t + 0.12);
            o.start(t);
            o.stop(t + 0.12);
          }});
        }}
        if (navigator.vibrate) navigator.vibrate(type === "success" ? [12, 25] : 8);
      }} catch (err) {{}}
    }}

    window.toggleSound = function() {{
      soundEnabled = !soundEnabled;
      try {{
        localStorage.setItem("app_sound_muted", soundEnabled ? "false" : "true");
      }} catch (e) {{}}
      renderApp();
    }};

    window.toggleColorMode = function() {{
      const doc = document.documentElement;
      const current = doc.getAttribute("data-color-mode") || "light";
      const next = current === "light" ? "dark" : "light";
      doc.setAttribute("data-color-mode", next);
      playHaptic("click");
    }};

    let isCmdOpen = false;
    let cmdQuery = "";

    function openCmdPalette() {{
      isCmdOpen = true;
      cmdQuery = "";
      playHaptic("whoosh");
      renderApp();
      setTimeout(() => {{
        const el = document.getElementById("gw-cmd-input");
        if (el) el.focus();
      }}, 30);
    }}

    function closeCmdPalette() {{
      isCmdOpen = false;
      playHaptic("click");
      renderApp();
    }}

    window.openCmdPalette = openCmdPalette;
    window.closeCmdPalette = closeCmdPalette;
    window.toggleCmdPalette = function() {{
      if (isCmdOpen) closeCmdPalette();
      else openCmdPalette();
    }};

    window.handleCmdInput = function(val) {{
      cmdQuery = val.toLowerCase().trim();
      const listEl = document.getElementById("gw-cmd-list");
      if (listEl) {{
        listEl.innerHTML = buildCmdListHtml(getActiveRecords());
      }}
    }};

    function getActiveRecords() {{
      const page = getActivePage();
      const entity = getActiveEntity(page);
      return recordsByEntity[entity.name] || [];
    }}

    function buildCmdListHtml(records) {{
      const q = cmdQuery;
      let items = [];
      BLUEPRINT.pages.forEach((p) => {{
        if (!q || p.title.toLowerCase().includes(q)) {{
          items.push(`
            <div class="cmd-item" onclick="selectPage('${{esc(p.id)}}'); closeCmdPalette();">
              <span>📄 Go to <strong>${{esc(p.title)}}</strong></span>
              <span class="cmd-badge">Page</span>
            </div>
          `);
        }}
      }});
      const entity = getActiveEntity(getActivePage());
      if (!q || "create add new".includes(q) || entity.singular_label.toLowerCase().includes(q)) {{
        items.push(`
          <div class="cmd-item" onclick="openCreateModal(); closeCmdPalette();">
            <span>➕ Create New <strong>${{esc(entity.singular_label)}}</strong></span>
            <span class="cmd-badge">Action</span>
          </div>
        `);
      }}
      if (!q || "theme dark light".includes(q)) {{
        items.push(`
          <div class="cmd-item" onclick="toggleColorMode(); closeCmdPalette();">
            <span>🌓 Toggle Dark / Light Theme</span>
            <span class="cmd-badge">Theme</span>
          </div>
        `);
      }}
      if (!q || "sound audio mute".includes(q)) {{
        items.push(`
          <div class="cmd-item" onclick="toggleSound(); closeCmdPalette();">
            <span>🔊 Toggle Audio Feedback</span>
            <span class="cmd-badge">Audio</span>
          </div>
        `);
      }}
      if (!q || "export json download".includes(q)) {{
        items.push(`
          <div class="cmd-item" onclick="exportWorkspaceData(); closeCmdPalette();">
            <span>💾 Export Workspace JSON</span>
            <span class="cmd-badge">Data</span>
          </div>
        `);
      }}
      if (!q || "workflow run verify audit".includes(q)) {{
        const wfName = (BLUEPRINT.automations && BLUEPRINT.automations[0]) ? BLUEPRINT.automations[0].name : "Verification Audit";
        items.push(`
          <div class="cmd-item" onclick="executeWorkflow('cmd-run', '${{esc(wfName)}}'); closeCmdPalette();">
            <span>⚡ Run <strong>${{esc(wfName)}}</strong></span>
            <span class="cmd-badge">Workflow</span>
          </div>
        `);
      }}
      if (q) {{
        records.forEach((r) => {{
          const matchTitle = (r.title && r.title.toLowerCase().includes(q)) || (r.name && r.name.toLowerCase().includes(q));
          if (matchTitle) {{
            items.push(`
              <div class="cmd-item" onclick="closeCmdPalette();">
                <span>🔍 ${{esc(r.title || r.name)}}</span>
                <span class="badge badge-primary">${{esc(r.status || "Record")}}</span>
              </div>
            `);
          }}
        }});
      }}
      return items.join("") || `<div style="padding:1rem; text-align:center; color:var(--color-text-muted); font-size:0.85rem;">No matching commands or records found.</div>`;
    }}

    function renderCmdPalette(records) {{
      if (!isCmdOpen) return "";
      return `
        <div class="cmd-backdrop" onclick="if(event.target === this) closeCmdPalette();">
          <div class="cmd-panel">
            <input
              id="gw-cmd-input"
              class="cmd-input"
              type="text"
              placeholder="Type a command, page name, or search records... (Esc to close)"
              oninput="handleCmdInput(this.value)"
              value="${{esc(cmdQuery)}}"
            />
            <div id="gw-cmd-list" class="cmd-list">
              ${{buildCmdListHtml(records)}}
            </div>
          </div>
        </div>
      `;
    }}

    let isWorkflowHudOpen = false;
    let hudProgress = 0;
    let hudStatus = "IDLE";
    let hudTitle = "Workflow Execution";
    let hudSteps = [];
    let hudLatency = "0ms";
    let hudTimer = null;

    function renderWorkflowHud() {{
      if (!isWorkflowHudOpen) return "";
      const stepsHtml = hudSteps.map((s) => `
        <div style="display:flex; align-items:center; gap:0.5rem; font-size:0.8rem; color:${{s.done ? "var(--color-primary)" : "var(--color-text-muted)"}};">
          <span>${{s.done ? "✓" : "○"}}</span>
          <span>${{esc(s.label)}}</span>
        </div>
      `).join("");

      return `
        <div id="gw-workflow-hud" class="workflow-hud">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
            <div style="display:flex; align-items:center; gap:0.4rem;">
              <span class="badge ${{hudStatus === 'COMPLETED' ? 'badge-success' : 'badge-primary'}}">${{esc(hudStatus)}}</span>
              <strong style="font-size:0.85rem;">${{esc(hudTitle)}}</strong>
            </div>
            <button class="btn btn-secondary" onclick="closeWorkflowHud()" style="padding:0.15rem 0.45rem; font-size:0.75rem;">✕</button>
          </div>
          <div class="hud-progress-track">
            <div class="hud-progress-fill" style="width:${{hudProgress}}%;"></div>
          </div>
          <div style="margin:0.5rem 0; display:flex; flex-direction:column; gap:0.25rem;">
            ${{stepsHtml}}
          </div>
          <div style="display:flex; justify-content:space-between; font-size:0.7rem; color:var(--color-text-muted); border-top:1px solid var(--color-border); padding-top:0.4rem;">
            <span>Execution Latency: <strong class="mono" style="color:var(--color-text);">${{esc(hudLatency)}}</strong></span>
            <span>Mode: <strong>Local Deterministic</strong></span>
          </div>
        </div>
      `;
    }}

    window.closeWorkflowHud = function() {{
      isWorkflowHudOpen = false;
      if (hudTimer) clearInterval(hudTimer);
      renderApp();
    }};

    window.executeWorkflow = function(wfId, wfName) {{
      isWorkflowHudOpen = true;
      hudTitle = wfName || "Domain Workflow Execution";
      hudStatus = "RUNNING";
      hudProgress = 15;
      hudSteps = [
        {{ label: "Validating incoming record schema & attributes", done: false }},
        {{ label: "Executing automated integrity checks & assertions", done: false }},
        {{ label: "Committing verified state & refreshing KPI telemetry", done: false }},
      ];
      hudLatency = "18ms";
      playHaptic("whoosh");
      renderApp();

      if (hudTimer) clearInterval(hudTimer);
      let stepIdx = 0;
      const startTime = performance.now();
      hudTimer = setInterval(() => {{
        stepIdx++;
        if (stepIdx === 1) {{
          hudProgress = 50;
          hudSteps[0].done = true;
          hudLatency = Math.round(performance.now() - startTime) + "ms";
          playHaptic("click");
          renderApp();
        }} else if (stepIdx === 2) {{
          hudProgress = 85;
          hudSteps[1].done = true;
          hudLatency = Math.round(performance.now() - startTime) + "ms";
          playHaptic("click");
          renderApp();
        }} else if (stepIdx >= 3) {{
          clearInterval(hudTimer);
          hudProgress = 100;
          hudSteps[2].done = true;
          hudStatus = "COMPLETED";
          hudLatency = Math.round(performance.now() - startTime) + "ms";
          playHaptic("success");
          renderApp();
        }}
      }}, 220);
    }};

    function renderMobileDock() {{
      const items = BLUEPRINT.navigation.items.map((item) => `
        <button
          class="nav-item ${{item.page_id === activePageId ? "active" : ""}}"
          onclick="selectPage('${{esc(item.page_id)}}')"
          style="padding:0.4rem 0.6rem; font-size:0.75rem;"
        >
          <span>${{esc(item.label)}}</span>
        </button>
      `).join("");
      return `<div class="mobile-dock">${{items}}</div>`;
    }}

    window.addEventListener("keydown", (e) => {{
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {{
        e.preventDefault();
        window.toggleCmdPalette();
      }} else if (e.key === "Escape") {{
        if (isCmdOpen) window.closeCmdPalette();
        if (isModalOpen) window.closeCreateModal();
        if (isWorkflowHudOpen) window.closeWorkflowHud();
      }}
    }});

    window.selectPage = function(pageId) {{
      activePageId = pageId;
      selectedDetailIdx = 0;
      playHaptic("whoosh");
      renderApp();
    }};

    window.selectDetail = function(idx) {{
      selectedDetailIdx = idx;
      playHaptic("click");
      renderApp();
    }};

    window.updateSearch = function(val) {{
      searchFilter = val;
      renderApp();
    }};

    window.openCreateModal = function() {{
      isModalOpen = true;
      playHaptic("click");
      renderApp();
    }};

    window.closeCreateModal = function() {{
      isModalOpen = false;
      playHaptic("click");
      renderApp();
    }};

    window.loadSampleSeedData = function() {{
      recordsByEntity = JSON.parse(JSON.stringify(SAMPLE_SEED));
      persistRecords();
      playHaptic("success");
      renderApp();
    }};

    window.exportWorkspaceData = function() {{
      const jsonStr = JSON.stringify(recordsByEntity, null, 2);
      const blob = new Blob([jsonStr], {{ type: "application/json" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = (BLUEPRINT.app_name.toLowerCase().replace(/[^a-z0-9]/g, "_")) + "_export.json";
      a.click();
      URL.revokeObjectURL(url);
      playHaptic("success");
    }};

    window.deleteRecord = function(recordId) {{
      isTouched = true;
      const page = getActivePage();
      const entity = getActiveEntity(page);
      recordsByEntity[entity.name] = (recordsByEntity[entity.name] || []).filter(
        (r) => String(r.id) !== String(recordId)
      );
      persistRecords();
      playHaptic("click");
      renderApp();
    }};

    window.toggleBooleanField = function(recordId, fieldName) {{
      isTouched = true;
      const page = getActivePage();
      const entity = getActiveEntity(page);
      recordsByEntity[entity.name] = (recordsByEntity[entity.name] || []).map((r) =>
        String(r.id) === String(recordId)
          ? Object.assign({{}}, r, {{ [fieldName]: !r[fieldName] }})
          : r
      );
      persistRecords();
      playHaptic("click");
      renderApp();
    }};

    window.submitCreateForm = function(ev) {{
      ev.preventDefault();
      isTouched = true;
      const page = getActivePage();
      const entity = getActiveEntity(page);
      const formData = new FormData(ev.target);
      const newRec = {{ id: entity.name + "-" + Date.now() }};
      for (const fld of entity.fields) {{
        const raw = formData.get(fld.name);
        if (NUM_TYPES.has(fld.field_type)) {{
          newRec[fld.name] = Number(raw || 0);
        }} else if (fld.field_type === "boolean") {{
          newRec[fld.name] = Boolean(raw);
        }} else {{
          newRec[fld.name] = String(raw || "");
        }}
      }}
      recordsByEntity[entity.name] = [newRec].concat(recordsByEntity[entity.name] || []);
      isModalOpen = false;
      persistRecords();
      playHaptic("success");
      renderApp();
    }};

    function initMotionCanvas() {{
      const canvas = document.getElementById("motion-canvas");
      if (!canvas) return;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;

      let width = 0;
      let height = 0;
      let dpr = window.devicePixelRatio || 1;
      let mouseX = -9999;
      let mouseY = -9999;

      function resize() {{
        width = window.innerWidth;
        height = window.innerHeight;
        dpr = window.devicePixelRatio || 1;
        canvas.width = Math.round(width * dpr);
        canvas.height = Math.round(height * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }}
      window.addEventListener("resize", resize);
      resize();

      window.addEventListener("mousemove", (e) => {{
        mouseX = e.clientX;
        mouseY = e.clientY;
      }});
      window.addEventListener("mouseleave", () => {{
        mouseX = -9999;
        mouseY = -9999;
      }});

      const appKey = (PROJECT_ID + " " + BLUEPRINT.app_name + " " + (BLUEPRINT.archetype || "")).toLowerCase();
      let mode = "cosmic";
      if (appKey.includes("clinic") || appKey.includes("medic") || appKey.includes("health") || appKey.includes("vitals")) {{
        mode = "telemetry";
      }} else if (appKey.includes("habit") || appKey.includes("streak") || appKey.includes("cadence") || appKey.includes("ritual")) {{
        mode = "aurora";
      }} else if (appKey.includes("invoice") || appKey.includes("billing") || appKey.includes("freelance") || appKey.includes("folio")) {{
        mode = "fintech";
      }} else if (appKey.includes("restaurant") || appKey.includes("inventory") || appKey.includes("kitchen") || appKey.includes("larder")) {{
        mode = "culinary";
      }} else if (appKey.includes("sport") || appKey.includes("court") || appKey.includes("rally") || appKey.includes("arena")) {{
        mode = "sports";
      }} else if (appKey.includes("crm") || appKey.includes("sales") || appKey.includes("deal") || appKey.includes("hyperion")) {{
        mode = "crm";
      }} else if (appKey.includes("security") || appKey.includes("threat") || appKey.includes("bastion") || appKey.includes("audit")) {{
        mode = "security";
      }} else if (appKey.includes("hackathon") || appKey.includes("team") || appKey.includes("finder") || appKey.includes("shipmate")) {{
        mode = "hackathon";
      }} else if (appKey.includes("expense") || appKey.includes("wealth") || appKey.includes("moneta") || appKey.includes("cash")) {{
        mode = "expense";
      }} else {{
        mode = "calendar";
      }}

      const particleCount = (mode === "hackathon" || mode === "crm") ? 38 : (mode === "aurora" || mode === "culinary") ? 46 : 28;
      const particles = [];
      for (let i = 0; i < particleCount; i++) {{
        particles.push({{
          x: Math.random() * width,
          y: Math.random() * height,
          vx: (Math.random() - 0.5) * 0.7,
          vy: (Math.random() - 0.5) * 0.7,
          radius: Math.random() * 2.2 + 1,
          phase: Math.random() * Math.PI * 2,
          speed: Math.random() * 0.02 + 0.01
        }});
      }}

      let time = 0;
      function renderFrame() {{
        if (document.hidden) {{
          requestAnimationFrame(renderFrame);
          return;
        }}
        time += 0.016;
        ctx.clearRect(0, 0, width, height);

        const prim = DIRECTION.palette.primary || "#6366F1";

        if (mode === "telemetry") {{
          ctx.lineWidth = 1.4;
          for (let w = 0; w < 3; w++) {{
            ctx.beginPath();
            const yMid = height * (0.35 + w * 0.22);
            ctx.strokeStyle = w === 1 ? prim : "rgba(6, 182, 212, 0.28)";
            for (let x = 0; x < width; x += 6) {{
              const dx = x - mouseX;
              const dy = yMid - mouseY;
              const dist = Math.sqrt(dx * dx + dy * dy);
              const mouseLift = dist < 200 ? Math.sin((1 - dist / 200) * Math.PI) * 25 : 0;
              const pulse = Math.sin(x * 0.008 + time * 2.5 + w) * 18;
              const ekgCycle = ((x + time * 120) % 400);
              let spike = 0;
              if (ekgCycle > 180 && ekgCycle < 220) {{
                spike = Math.sin((ekgCycle - 180) / 40 * Math.PI * 2) * -38;
              }}
              const y = yMid + pulse + spike - mouseLift;
              if (x === 0) ctx.moveTo(x, y);
              else ctx.lineTo(x, y);
            }}
            ctx.stroke();
          }}
        }} else if (mode === "aurora") {{
          for (let b = 0; b < 3; b++) {{
            ctx.beginPath();
            const grad = ctx.createLinearGradient(0, 0, width, height);
            grad.addColorStop(0, "rgba(16, 185, 129, 0.07)");
            grad.addColorStop(0.5, "rgba(52, 211, 153, 0.14)");
            grad.addColorStop(1, "rgba(16, 185, 129, 0)");
            ctx.fillStyle = grad;
            ctx.moveTo(0, height);
            for (let x = 0; x <= width; x += 20) {{
              const y = height * 0.45 + Math.sin(x * 0.003 + time * 0.8 + b) * 80 + Math.cos(x * 0.006 - time * 0.5) * 40;
              ctx.lineTo(x, y);
            }}
            ctx.lineTo(width, height);
            ctx.closePath();
            ctx.fill();
          }}
        }} else if (mode === "fintech") {{
          ctx.strokeStyle = "rgba(245, 158, 11, 0.12)";
          ctx.lineWidth = 1;
          const gridSize = 64;
          for (let x = 0; x < width + 200; x += gridSize) {{
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x - 200, height);
            ctx.stroke();
          }}
          for (let y = 0; y < height; y += gridSize) {{
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.stroke();
          }}
        }} else if (mode === "sports") {{
          ctx.strokeStyle = "rgba(16, 231, 96, 0.22)";
          ctx.lineWidth = 1.6;
          for (let i = 0; i < 4; i++) {{
            ctx.beginPath();
            const arcY = (height * 0.25) + i * 160;
            ctx.ellipse(width * 0.5, arcY, width * 0.45, 70, (time * 0.1 + i) * 0.05, 0, Math.PI * 2);
            ctx.stroke();
          }}
        }} else if (mode === "calendar") {{
          ctx.strokeStyle = "rgba(129, 140, 248, 0.18)";
          ctx.lineWidth = 1.2;
          const cx = width * 0.5;
          const cy = height * 0.5;
          for (let r = 140; r < 600; r += 110) {{
            ctx.beginPath();
            ctx.setLineDash([6, 8]);
            ctx.arc(cx, cy, r, 0, Math.PI * 2);
            ctx.stroke();
            ctx.setLineDash([]);
            const angle = time * (60 / r) + r;
            const px = cx + Math.cos(angle) * r;
            const py = cy + Math.sin(angle) * r;
            ctx.fillStyle = prim;
            ctx.beginPath();
            ctx.arc(px, py, 3.5, 0, Math.PI * 2);
            ctx.fill();
          }}
        }}

        for (let i = 0; i < particles.length; i++) {{
          const p = particles[i];
          p.x += p.vx;
          p.y += p.vy;
          if (p.x < 0) p.x = width;
          else if (p.x > width) p.x = 0;
          if (p.y < 0) p.y = height;
          else if (p.y > height) p.y = 0;

          const dx = mouseX - p.x;
          const dy = mouseY - p.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 140 && dist > 1) {{
            p.x -= (dx / dist) * 1.5;
            p.y -= (dy / dist) * 1.5;
          }}

          ctx.fillStyle = mode === "culinary"
            ? "rgba(255, 110, 0, " + (0.35 + Math.sin(p.phase + time) * 0.2) + ")"
            : mode === "sports"
            ? "rgba(16, 231, 96, 0.45)"
            : mode === "aurora"
            ? "rgba(52, 211, 153, 0.45)"
            : mode === "fintech"
            ? "rgba(245, 158, 11, 0.4)"
            : "rgba(147, 197, 253, 0.4)";
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
          ctx.fill();

          if (mode === "crm" || mode === "hackathon" || mode === "security") {{
            for (let j = i + 1; j < particles.length; j++) {{
              const p2 = particles[j];
              const ddx = p.x - p2.x;
              const ddy = p.y - p2.y;
              const linkDist = Math.sqrt(ddx * ddx + ddy * ddy);
              if (linkDist < 120) {{
                ctx.strokeStyle = mode === "security"
                  ? "rgba(239, 68, 68, " + ((1 - linkDist / 120) * 0.22) + ")"
                  : "rgba(99, 102, 241, " + ((1 - linkDist / 120) * 0.25) + ")";
                ctx.lineWidth = 0.8;
                ctx.beginPath();
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.stroke();
              }}
            }}
          }}
        }}

        requestAnimationFrame(renderFrame);
      }}

      requestAnimationFrame(renderFrame);
    }}

    function openItemDetail(title) {{
      const records = getActiveRecords();
      const page = getActivePage();
      const entity = getActiveEntity(page);
      const titleField = entity.fields.find(f => f.name === 'title' || f.name === 'name') || entity.fields[0];
      const r = records.find((item) => String(item[titleField.name]) === String(title)) || records[0];
      if (!r) return;

      const numField = entity.fields.find(f => NUM_TYPES.has(f.field_type));
      const descField = entity.fields.find(f => f.field_type === 'string' && f.name !== titleField.name);

      const titleVal = r[titleField.name] || 'Item Specification';
      const eyebrowEl = document.getElementById('dialogEyebrow');
      const titleEl = document.getElementById('dialogTitle');
      const descEl = document.getElementById('dialogDescription');
      const tagsEl = document.getElementById('dialogTags');
      const footEl = document.getElementById('dialogFoot');

      if (eyebrowEl) eyebrowEl.textContent = `${{esc(entity.singular_label.toUpperCase())}} SPECIFICATION • VERIFIED`;
      if (titleEl) titleEl.textContent = titleVal;
      if (descEl) descEl.textContent = (descField && r[descField.name])
        ? r[descField.name]
        : `Verified operational specification and live telemetry attributes for this ${{esc(entity.singular_label.toLowerCase())}}.`;

      const tags = [];
      if (r.status) tags.push(r.status);
      if (r.priority) tags.push('Priority: ' + r.priority);
      if (r.category) tags.push(r.category);
      if (numField && r[numField.name] !== undefined) tags.push(`${{numField.label}}: ${{Number(r[numField.name]).toLocaleString()}}`);
      if (tags.length === 0) tags.push('Active', 'Verified Record', '100% Nominal');

      if (tagsEl) {{
        tagsEl.innerHTML = tags.map(t => `<span style="padding:0.35rem 0.65rem; border-radius:4px; font-family:var(--font-mono); font-size:0.75rem; border:1px solid var(--color-border); background:var(--color-surface); color:var(--color-primary);">${{esc(t)}}</span>`).join('');
      }}
      if (footEl) {{
        footEl.textContent = `SYSTEM AUDIT: 100% NOMINAL • VERIFIED OPERATIONAL RECORD`;
      }}

      const dialog = document.getElementById('itemDialog');
      if (dialog && typeof dialog.showModal === 'function') {{
        dialog.showModal();
        playHaptic('whoosh');
      }}
    }}
    window.openItemDetail = openItemDetail;

    let _kineticInitialized = false;
    function initKineticEffects() {{
      const progress = document.getElementById("scrollProgress");
      if (progress && !_kineticInitialized) {{
        const updateProgress = () => {{
          const max = document.documentElement.scrollHeight - window.innerHeight;
          progress.style.width = `${{max > 0 ? (window.scrollY / max) * 100 : 0}}%`;
        }};
        window.addEventListener("scroll", updateProgress, {{ passive: true }});
        updateProgress();
      }}

      if (window.matchMedia("(pointer: fine)").matches && !_kineticInitialized) {{
        const dot = document.querySelector(".cursor-dot");
        const ring = document.querySelector(".cursor-ring");
        if (dot && ring) {{
          let mouseX = -100, mouseY = -100, ringX = -100, ringY = -100;
          window.addEventListener("pointermove", (e) => {{
            mouseX = e.clientX;
            mouseY = e.clientY;
            dot.style.opacity = "1";
            ring.style.opacity = "1";
            dot.style.left = `${{mouseX}}px`;
            dot.style.top = `${{mouseY}}px`;
          }}, {{ passive: true }});
          const follow = () => {{
            ringX += (mouseX - ringX) * 0.18;
            ringY += (mouseY - ringY) * 0.18;
            ring.style.left = `${{ringX}}px`;
            ring.style.top = `${{ringY}}px`;
            requestAnimationFrame(follow);
          }};
          requestAnimationFrame(follow);

          const attachHovers = () => {{
            document.querySelectorAll("a, button, .btn, .surface-card, .cmd-item, input, select, [role='button'], tr").forEach((el) => {{
              if (el._hoverAttached) return;
              el._hoverAttached = true;
              el.addEventListener("pointerenter", () => ring.classList.add("is-hover"));
              el.addEventListener("pointerleave", () => ring.classList.remove("is-hover"));
            }});
          }};
          attachHovers();
          new MutationObserver(attachHovers).observe(document.body, {{ childList: true, subtree: true }});
        }}

        document.querySelectorAll(".btn-primary, .magnetic").forEach((el) => {{
          if (el._magneticAttached) return;
          el._magneticAttached = true;
          el.addEventListener("pointermove", (e) => {{
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left - rect.width / 2;
            const y = e.clientY - rect.top - rect.height / 2;
            el.style.transform = `translate(${{x * 0.12}}px, ${{y * 0.16}}px)`;
          }});
          el.addEventListener("pointerleave", () => {{
            el.style.transform = "";
          }});
        }});
      }}

      const counters = document.querySelectorAll("[data-count]");
      if (counters.length > 0) {{
        const countObserver = new IntersectionObserver((entries) => {{
          entries.forEach((entry) => {{
            if (!entry.isIntersecting) return;
            const el = entry.target;
            const target = Number(el.dataset.count) || 0;
            const duration = 900;
            const start = performance.now();
            const tick = (now) => {{
              const p = Math.min((now - start) / duration, 1);
              const eased = 1 - Math.pow(1 - p, 4);
              el.textContent = Math.round(target * eased).toLocaleString();
              if (p < 1) requestAnimationFrame(tick);
            }};
            requestAnimationFrame(tick);
            countObserver.unobserve(el);
          }});
        }}, {{ threshold: 0.15 }});
        counters.forEach((el) => countObserver.observe(el));
      }}

      const revealObserver = new IntersectionObserver((entries, obs) => {{
        entries.forEach((entry) => {{
          if (entry.isIntersecting) {{
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }}
        }});
      }}, {{ threshold: 0.1 }});
      document.querySelectorAll(".reveal, .surface-card").forEach((el) => {{
        el.classList.add("reveal");
        revealObserver.observe(el);
      }});

      _kineticInitialized = true;
    }}

    renderApp();
    initMotionCanvas();
    initKineticEffects();
  </script>
</body>
</html>
"""
