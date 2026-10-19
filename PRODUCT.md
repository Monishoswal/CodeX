# Product: CodeX

## Overview
CodeX is a deterministic generative software platform that turns natural-language business instructions into verified, inspectable, and replayable full-stack software applications (React + FastAPI + SQLite).

## Target User & Situation
Engineers, workflow architects, and business domain analysts who need to build and verify deterministic data pipelines and operational companion apps from natural-language instructions without letting AI bypass deterministic business logic or AST sandboxing.

## Core Mechanisms & Two-Layer Guarantee
1. **Layer 1: Deterministic Engine (Source of Truth)**
   - Pure Python workflow execution DAG with Kahn's algorithm cycle detection and closed type checking.
   - Zero `eval()` / zero `exec()` sandboxed AST expressions.
   - Deterministic replay with SHA-256 state snapshots and independent reference test oracles.
2. **Layer 2: Generative Intelligence (Proposer & Assistant)**
   - Plain-English interpretation and 4-tier recommendation system.
   - Typed workflow specification and full-stack application scaffolding.

## 7 Pipeline Stages
1. **Describe**: Plain-English intent compilation & sample data ingestion.
2. **Understand**: Domain analysis, entities, business rules, and validation constraints.
3. **Features**: 4-tier recommendations (Essential, High-Value, Optional, Future).
4. **Specification**: Formally verified, typed JSON workflow specification.
5. **Workflow**: Interactive React Flow directed acyclic graph (DAG) canvas.
6. **Tests**: Automated 8-scenario deterministic verification against independent oracle.
7. **Built App**: Fully runnable full-stack application export with live preview and download bundle.

## Platform & Constraints
- Web application (Vite + React + Tailwind CSS + Lucide Icons + Radix UI + React Flow).
- Backend (FastAPI + Uvicorn + Pydantic v2 + SQLite).
- Strict WCAG 2.1 AA contrast compliance and zero data-leakage guarantees.
