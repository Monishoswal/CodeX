---
name: "CodeX Studio / Cyber-Editorial"
description: "Dark minimalist brutalist studio aesthetic inspired by high-end design ateliers and industrial telemetry interfaces"
colors:
  bg: "#08080A"
  surface: "#111114"
  surface-2: "#18181C"
  surface-highlight: "#FFFFFF"
  border: "#26262B"
  border-subtle: "#1C1C20"
  border-bright: "#404048"
  text: "#F4F4F5"
  text-muted: "#8E8E93"
  text-inverse: "#000000"
  status-ready: "#22C55E"
  status-ready-bg: "#052E16"
  status-warn: "#F59E0B"
  status-error: "#EF4444"
typography:
  display:
    fontFamily: "'Space Grotesk', 'JetBrains Mono', monospace"
    fontSize: "1.25rem"
    fontWeight: 700
    letterSpacing: "0.05em"
  mono:
    fontFamily: "'JetBrains Mono', 'Space Mono', ui-monospace, SFMono-Regular, monospace"
    fontSize: "0.8125rem"
    letterSpacing: "0.02em"
rounded:
  sm: "2px"
  md: "4px"
  lg: "6px"
---

# CodeX Studio Design System

## Overview
A hyper-focused, dark brutalist editorial interface designed for high-dexterity software compilation. Replaces generic SaaS pastel gradients and bubbly cards with precision wireframe lines, stark contrast, disciplined monospaced typography, and inverted solid white active highlights.

## Colors
- **Void Background (`#08080A`)**: Ground truth canvas, minimizing eye strain during extended workflow inspection.
- **Studio Charcoal (`#111114`)**: Secondary docked surfaces, sidebars, and card frames.
- **Hairline Wireframe (`#26262B`)**: 1px crisp architectural dividers, defining modular zones without visual weight.
- **Inverted Solid Active (`#FFFFFF` on `#000000`)**: Key interactive focal states. When a step, tab, or tool is active, it inverts into a solid white badge with pitch black typography.
- **Telemetry Indicators (`#22C55E` / `#052E16`)**: Minimalist status beacons for deterministic engine health.

## Typography
- **Monospace Discipline**: Pure monospaced / geometric technical typography across all telemetry, code, step counters, parameters, and labels.
- **Tracking & Hierarchy**: Uppercase micro-labels (`[ 01 ] DESCRIBE`, `SYS // ENGINE READY`) with deliberate tracking (`0.05em` to `0.1em`).
- **Tabular Figures**: Numeric statistics and timestamps use strictly tabular figures for mathematical alignment.

## Layout
- **Architectural Grid**: Strict column divisions inspired by technical blueprints and editorial portfolios.
- **Docked Studio Header**: Compact top status strip displaying project path, telemetry flags, and system readiness.
- **Studio Navigation Index**: Left modular index displaying pipeline stages with status beacons and active inverted pills.
- **Footer Telemetry Strip**: Keyboard shortcuts, system state, and AST safety verification signals.

## Elevation & Depth
- **Zero Heavy Shadows**: Avoid soft diffuse colored shadows. Depth is communicated strictly via 1px hairline border contrast (`#26262B` vs `#404048`) and surface luminescence.

## Shapes
- **Crisp Geometry**: Hard or micro-radii (2px - 4px) evoking hardware instrument racks and studio monitors.
- **Inverted Selection Blocks**: Sharp rectangular or micro-rounded pills.

## Components
- **Step Pill**: Inactive: subtle text with ghost border. Active: solid inverted white block with black text.
- **Prompt Terminal**: Monospaced text canvas with subtle cursor glow and real-time execution shortcuts.
- **Data Tables & Flow Nodes**: High-contrast wireframe frames with status borders and legible monospaced ports.

## Do's and Don'ts
- **DO** use uppercase micro-labels and technical brackets (`[ 01 ]`, `SYS // READY`, `[ CTRL+ENTER ]`).
- **DO** use the high-contrast inverted white highlight for active selection.
- **DON'T** use purple or blue pastel gradients.
- **DON'T** nest cards inside cards with soft diffuse drop shadows.
- **DON'T** use generic bubbly rounded corners (`rounded-2xl`). Keep shapes architectural and precise.
