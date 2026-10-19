# CodeX Agent Team Audit & Prerequisite Verification (Milestone A0)

**Date**: 2026-10-19  
**Status**: Prerequisites Evaluated — Prerequisite 1 requires live runner execution wiring in `verify_build`.  
**Git Checkpoint Tag**: `before-subagents` (verified at HEAD)

---

## 1. Prerequisites Verification (Section 1)

| # | Prerequisite | Current Status | Findings & Evidence |
| :--- | :--- | :--- | :--- |
| **1** | **Real Verifier**<br>`engine/builder/verifier.py` runs install, typecheck, build, backend tests, starts backend and calls `/api/health`. | **PARTIAL / NEEDS UPGRADE** | `verifier.py` performs AST parsing, JSON validation, file completeness checks, and feature contract inspection, but live runner execution (`npm install`, `npm run build`, `npm run typecheck`, `pytest`, backend boot + `/api/health`) is gated behind `if runner and run_live_checks:` where `run_live_checks` defaults to `False`. In `orchestrator.py:79`, `verify_build(plan=plan, sandbox=sandbox)` does not pass a runner or enable live commands. |
| **2** | **No Silent Fallbacks**<br>No `_synthesize_fallback_*`; empty, truncated, or invalid AI output raises typed errors. | **CONFIRMED PASSED** | All `_synthesize_fallback_*` methods were permanently deleted from `coder.py`. In `engine/errors.py`, `EmptyResponseError`, `TruncatedResponseError`, `FilteredResponseError`, `OutputSyntaxError`, and `VerificationFailedError` are strictly raised. Verified by `apps/api/tests/test_error_taxonomy.py`. |
| **3** | **Complete Scaffold**<br>Frontends include `tsconfig.json`, `tailwind.config.js`, `postcss.config.js` and build cleanly. | **CONFIRMED PASSED** | `engine/builder/scaffold.py` emits all 8 standardized build files. Production builds in `apps/web` compile cleanly with `tsc && vite build`. Verified by `apps/api/tests/test_scaffold_integrity.py`. |
| **4** | **Clean Sandbox Environment**<br>Commands run without inherited secrets (`GROQ_API_KEY`, `GEMINI_API_KEY`, etc. not visible). | **CONFIRMED PASSED** | `get_sanitized_environment()` in `engine/sandbox/runner.py` filters against `SAFE_ENV_KEYS` and removes `BLOCKED_SECRET_SUBSTRINGS` (`KEY`, `SECRET`, `TOKEN`, `AUTH`, `GROQ`, `GEMINI`, `OPENAI`, `JWT`). Verified by `test_runner_environment_strips_api_keys_and_secrets`. |
| **5** | **Multi-File Generation**<br>Multi-file generation exists or is planned in the same change; a single-call `App.tsx` is not acceptable. | **PLANNED IN THIS CHANGE** | Currently, `coder.py` emits `models.py`, `main.py`, `test_api.py`, `requirements.txt`, and a monolithic `App.tsx`. Milestones A4 and A5 will decompose this into modular files (`backend/routers/`, `backend/schemas/`, `frontend/src/components/`, `frontend/src/pages/`, `frontend/src/api/client.ts`). |

---

## 2. Current Builder Architecture vs. Subagent Team Architecture

### Current Builder Flow (`engine/builder/`)
```
Prompt 
  --> Stage 1: Understand (ProductUnderstanding)
  --> Stage 2: Plan (ProjectPlan, WorkflowDefinition)
  --> Stage 3: Build (coder.py: models.py, main.py, monolithic App.tsx, scaffold)
  --> Stage 4: Verify (verifier.py: AST parse, JSON validity, feature contracts)
  --> Stage 5: Look Review (reviewer.py: WCAG AA contrast, placeholder scan, Playwright)
  --> Stage 6: Repair (repairer.py: bounded regeneration loop)
  --> Stage 7: Report (reporter.py: FeatureStatus, BuildReport)
```

### Target Subagent Team Flow (`engine/agents/`)
```
Prompt 
  --> Coordinator (Deterministic Orchestration)
        |-- 1. Architect Agent: ProjectPlan, ApiContract (frozen to contracts/api.json),
        |      FileOwnershipMap, DataModel, WorkflowGraph (typed execution graph)
        |-- 2. Deterministic Tool: Generate TypeScript types + API client skeleton from ApiContract
        |-- 3. User Approval Gate (Plain language plan review)
        |-- 4. Parallel / Scheduled Engineers:
        |      |-- Backend Engineer (scoped to backend/**): routers, models, schemas, workflow logic, tests
        |      |-- Frontend Engineer (scoped to frontend/**): pages, components, hooks, design tokens
        |-- 5. Real Sandbox Verifier: live npm build, typecheck, pytest, uvicorn boot + /api/health
        |      |-- Failures routed by FileOwnershipMap to owning engineer
        |-- 6. Workflow Mapper: AST code index, step-to-code mapping, unmapped step gate
        |-- 7. Security Reviewer: Secret scan, npm/pip audit, auth & IDOR tests, vulnerability review
        |-- 8. Design Critic: Playwright desktop & mobile screenshots, vision rubric review
        |-- 9. Build Report & agent_runs persistence
```

---

## 3. What Changes

1. **New Package `engine/agents/`**:
   - `base.py`: Agent abstract protocol, execution loop, token/time budgets, input/output schemas.
   - `coordinator.py`: Deterministic state machine, concurrency queue, rate-limit backoff, failure routing.
   - `contracts.py`: Structured Pydantic contracts (`ApiContract`, `FileOwnershipMap`, `WorkflowMap`, `DesignCritique`, `SecurityFindings`, `EngineerReport`).
   - `ownership.py`: Path permission checker enforcing engineer boundaries (`backend/**` vs `frontend/**`).
   - `store.py`: Versioned artifact storage and `agent_runs` database persistence.
   - `events.py`: Typed progress event streaming for UI timeline.
   - Agent implementations: `architect.py`, `backend_engineer.py`, `frontend_engineer.py`, `design_critic.py`, `security_reviewer.py`, `workflow_mapper.py`.
   - `prompts/`: Role-specific Markdown system prompts.

2. **Real Verifier Live Execution**:
   - Update `engine/builder/verifier.py` and `engine/sandbox/runner.py` so that verification executes real live sandbox checks (`backend_deps`, `backend_typecheck`, `backend_tests`, `backend_boot` + `/api/health`, `frontend_deps`, `frontend_typecheck`, `frontend_build`).

3. **Deterministic Type Generator**:
   - Tool to compile `contracts/api.json` into `frontend/src/api/client.ts` and `frontend/src/api/types.ts`.

4. **Database Migration**:
   - Add `AgentRunModel` (`agent_runs` table) in `apps/api/models.py`.

5. **UI Agent Timeline**:
   - Update `apps/web/src/components/screens/BuildScreen.tsx` to render agent timeline, live status, and structured report sections.
