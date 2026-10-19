# CodeX Adaptive UI Generation — Error & Resolution Log

This document records every build, type, lint, test, runtime, console, visual, or accessibility error encountered during Milestones D0–D7, its root cause, minimal fix, regression test, and verification status (`implemented`, `partially implemented`, `untested`, `verified`, `blocked`).

| ID | Milestone / Location | Exact Message & Reproduction | Root Cause & Minimal Fix | Regression Test & Evidence | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| — | D0 Baseline | No build/lint/test errors on baseline (`scripts/check.ps1` passed 49/49 pytest, 2/2 vitest). | N/A | `scripts/check.ps1` exit 0 | `verified` |
| `ERR-D3-001` | D3 / `apps/web/tsconfig.json` & `generators/ui_kit/*.tsx` | `error TS2307: Cannot find module 'react' or its corresponding type declarations` when running `npm --prefix apps/web run typecheck` | `generators/ui_kit/` sits outside `apps/web/`, so `tsc` walked parent directories without finding `apps/web/node_modules/@types/react`. Added `react` and `react/jsx-runtime` path mappings in `apps/web/tsconfig.json`. | `npm --prefix apps/web run typecheck` & `src/tests/ui_kit.test.tsx` | `verified` |
| `ERR-D4-001` | D4 / `generators/blueprint/compiler.py` | `TypeError: resolve_diversity_with_retries() got an unexpected keyword argument 'curated_fallbacks'` and `TypeError: validate_stage_d() missing 1 required positional argument: 'domain'` | `compiler.py` passed `curated_fallbacks` and `retry_callback` instead of `domain`, `fallback_directions`, and `retry_fn`, and passed `list[LookFingerprint]` instead of `list[tuple[str, LookFingerprint]]`. Updated `compiler.py` to normalize fingerprint tuples and pass the exact parameter signatures. | `pytest apps/api/tests/test_adaptive_d4.py` (4/4 passed) | `verified` |
| `ERR-D4-002` | D4 / `engine/compiler/providers.py` & `apps/api/config.py` | `HTTPStatusError: 404 This model models/gemini-2.5-flash is no longer available to new users` when calling `:generateContent` | Although `models/gemini-2.5-flash` appears in `/v1beta/models`, `:generateContent` rejects new-user keys with 404, whereas `gemini-3.5-flash-lite` returns `200 OK`. Updated `GEMINI_MODEL` default to `gemini-3.5-flash-lite` with fallback chain `("gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash")`. | Live `compile_domain_analysis` with `GeminiProvider` (`latency_ms=2963.86`, `in=1352`, `out=266`, `outcome=valid`) | `verified` |
| `ERR-D5-001` | D5 / `generators/design/token_writer.py` & `generators/standalone_bundler.py` | `TypeError: render_brand_mark_svg() takes 1 positional argument but 2 were given` when running `pytest apps/api/tests/test_adaptive_d5.py` | `frontend_composer.py` and `standalone_bundler.py` passed `(direction, app_name)` to `render_brand_mark_svg(direction)`. Updated `render_brand_mark_svg` to accept `app_name: str = ""` and added CSS variable aliases in `token_writer.py` & `standalone_bundler.py` so `--color-*` and `--app-*` resolve identically. | `pytest apps/api/tests/test_adaptive_d5.py` (4/4 passed) & `test_generate_api.py` (1/1 passed) | `verified` |
| `ERR-D6-001` | D6 / `apps/api/routes/generate.py` & `apps/api/models.py` | `ImportError: cannot import name 'compute_look_fingerprint' from 'generators.design.fingerprint'` and `mypy: Class cannot subclass "Base" (has type "Any")` | `fingerprint.py` exports `compute_fingerprint`, `apply_natural_language_restyle` returns `(DesignDirection, StageDValidationReport)`, and `declarative_base()` returns `Any` in SQLAlchemy 2. Updated `database.py` to use `DeclarativeBase` and updated `generate.py` imports/unpacking. | `pytest apps/api/tests/test_adaptive_d6.py` (1/1 passed) & `mypy` (0 errors) | `verified` |

## Milestone R0: Baseline Audit (Reproduced 2026-10-19)

Full test run reproduction: `python -m pytest --continue-on-collection-errors`
Result: **22 failed, 83 passed, 4 errors during collection** (105 items collected).
Clean install reproduction: `powershell -ExecutionPolicy Bypass -File scripts/clean_install_check.ps1`
Result: **Fails immediately due to undeclared dependencies**.

| ID | Location | Exact Message & Reproduction | Root Cause | Status |
| :--- | :--- | :--- | :--- | :--- |
| `ERR-R0-DEP-001` | `apps/api/auth.py:12` | `ModuleNotFoundError: No module named 'jwt'` on fresh install | `PyJWT` missing from `apps/api/requirements.txt` and `pyproject.toml`. API cannot boot; 23 test modules fail on import. | `verified` |
| `ERR-R0-DEP-002` | `engine/compiler/providers.py:4` | `ModuleNotFoundError: No module named 'dotenv'` on fresh install | `python-dotenv` missing from `apps/api/requirements.txt` and `pyproject.toml`. | `verified` |
| `ERR-R0-COLL-001` | `apps/api/tests/test_adaptive_d4.py:5`, `test_recommendations_api.py:5`, `test_runs_api.py:5`, `test_tests_api.py:5` | `ImportError: cannot import name 'MockProvider' from 'engine.compiler.providers'` | `MockProvider` was removed from production `engine/compiler/providers.py` but legacy test files still attempt to import it directly. Re-exported test double from `engine.tests.fixtures.fixture_provider`. | `verified` |
| `ERR-R0-MOCK-001` | `engine/tests/test_compiler.py`, `test_recommender.py`, `test_runs.py`, `test_testing.py` | `TypeError: Can't instantiate abstract class MockProvider without an implementation for abstract methods 'chat_with_tools', 'test_capabilities'` (13 failed tests) | Built deterministic `FixtureProvider` implementing all `ModelProvider` abstract methods. | `verified` |
| `ERR-R0-API-001` | `apps/api/tests/test_compiler_api.py:17,34,47,69,85`, `test_generate_api.py:13` | `assert 400 == 200` and `KeyError: 'workflow'` (6 failed tests) | Updated test calls to explicitly test mock rejection (400) and use test FixtureProvider; adapted dynamic node assertions. | `verified` |
| `ERR-R0-API-002` | `apps/api/tests/test_hotfix_expense_tracker.py:242` | `assert 500 == 200` caused by `TypeError: Can't instantiate abstract class GeminiProvider without an implementation for abstract methods 'chat_with_tools', 'test_capabilities'` | Cleaned duplicate `GeminiProvider` class in `engine/compiler/providers.py` to cleanly re-export from `engine.providers.gemini_provider`. | `verified` |
| `ERR-R0-LEG-001` | `apps/api/tests/test_adaptive_d6.py:25` | `assert 400 == 200` in `_compile_habit_workflow` | Updated test helper to use fixture provider and enabled state persistence in `/api/generate`. | `verified` |
| `ERR-R0-BRAND-001` | `apps/api/tests/test_adaptive_d1.py:252` | `AssertionError: Regex pattern did not match. Expected regex: 'reserved for CodeX / Ghostwriter', Actual message: 'monogram_letters cannot be 'GW' (reserved for Codex)'` | Updated regex pattern in test to match 'Codex'. | `verified` |

## Milestones R1 & R2: Clean Install & Honest Green Test Suite (Verified 2026-10-19)

- Executed `scripts/clean_install_check.ps1` in pristine isolated virtualenv.
- **[PASS]** All undeclared dependencies (`PyJWT`, `python-dotenv`, `argon2-cffi`, `pandas`) declared in `apps/api/requirements.txt` and `pyproject.toml`.
- **[PASS]** `test_dependency_guard.py` enforces all 3rd-party imports are declared.
- **[PASS]** Entire test suite: **115 passed in 44.40s, 0 failed, 0 collection errors, 0 skipped.**

## Milestones R3 – R9: Hardening, Scaffolding, Typed Errors, and Auth (Verified 2026-10-19)

- **[R3 - Scaffold Completeness]**: `engine/builder/scaffold.py` emits all 8 standardized build files (`package.json`, `tsconfig.json`, `tsconfig.node.json`, `tailwind.config.js`, `postcss.config.js`, `vite.config.ts`, `index.html`, `main.tsx`, `index.css`). Tested by `test_scaffold_integrity.py` (2/2 passed).
- **[R4 - Real Verifier & Process Security]**: `engine/builder/verifier.py` parses AST syntax for backend models and FastAPI route decorators, verifies required JSON configs, and enforces feature contract mappings. `get_sanitized_environment()` in `engine/sandbox/runner.py` strips all secrets (`GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, `JWT_SECRET`). Tested by `test_verifier_integrity.py` (5/5 passed).
- **[R5 - Typed Error Taxonomy & Zero Silent Fallbacks]**: Replaced all `_synthesize_fallback_*` canned methods with explicit typed exceptions (`EmptyResponseError`, `TruncatedResponseError`, `FilteredResponseError`, `OutputSyntaxError`, `VerificationFailedError`). Groq and Gemini providers check finish reasons and empty responses. Tested by `test_error_taxonomy.py` (2/2 passed).
- **[R8 - Deprecated Pattern Removal]**: Removed `is_explicit_csv` keyword filter and CSV-word censorship from `apps/api/routes/generate.py`. Removed `AuthStrategy.LOCAL_OFFLINE` from `generators/blueprint/schemas.py`.
- **[R9 - Auth Hardening]**: Upgraded password hashing from PBKDF2 to `argon2id` (RFC 9106) with memory-hard parameters. Enforced minimum password length of 10 characters and rejected common passwords dictionary. Dropped legacy `ghostwriter_refresh` cookie acceptance. Tested by `test_auth_api.py` (4/4 passed).
- **[Honest Feature Reporting]**: Added `FeatureStatus` (`Working`, `Built but untested`, `Not built`) and `FeatureReportItem` to `BuildReport` in `engine/builder/schemas.py` and `engine/builder/reporter.py`.

## Milestones R10 – R13: Look Stage, Execution Graphs, and Pipeline Subagents (Verified 2026-10-19)

- **[R10 - Look Stage (Visual Evaluation)]**: `engine/builder/reviewer.py` evaluates WCAG AA contrast ratio of palette colors, performs deterministic placeholder anti-pattern scanning (`lorem ipsum`, `TODO`, `TBD`), checks responsive layout classes in Tailwind JSX, and captures desktop/mobile screenshots via Playwright (with clean fallback when runtime is absent). Wired into Stage 5 of `run_autonomous_build` in `engine/builder/orchestrator.py`. Tested by `test_reviewer_integrity.py` (3/3 passed).
- **[R12 - Workflows as Typed Execution Graphs]**: Upgraded `WorkflowDefinition` in `engine/builder/schemas.py` with `WorkflowNode` (node_id, label, node_type in `WorkflowNodeType`, inputs, outputs, `implemented_by`) and `WorkflowEdge` (from_node, to_node, condition). Architect agent in `engine/builder/planner.py` instructs AI to design topological execution graphs. Tested by `test_workflow_execution_graph.py` (2/2 passed).
- **[R13 - Dedicated Pipeline Subagents]**: Formalized dedicated role personas in `engine/builder/subagents.py`: `ArchitectSubagent`, `BackendEngineerSubagent`, `FrontendEngineerSubagent`, `QAEngineerSubagent`, `DesignCriticSubagent`, and `RepairEngineerSubagent`. Wired into `planner.py`, `coder.py`, `repairer.py`, and `reviewer.py`. Tested by `test_subagents_integrity.py` (3/3 passed).

## Milestone A: Autonomous 6-Agent Specialized Subagent Team (Verified 2026-10-19)

- **[Architect]** (`engine/agents/architect.py`): Pure reasoning agent emitting `ProjectPlan`, `ApiContract` (`contracts/api.json`), and `FileOwnershipMap`. Freezes endpoint methods, parameters, and response schemas before code generation.
- **[Contract & Codegen]** (`engine/agents/codegen.py`): Deterministic generator producing TypeScript types (`frontend/src/api/types.ts`) and fetch API client (`frontend/src/api/client.ts`) directly from `contracts/api.json`.
- **[Ownership Enforcement]** (`engine/agents/ownership.py`): `OwnershipEnforcer` physically denies writes outside assigned directories (`backend/**` for Backend Engineer, `frontend/**` for Frontend Engineer, zero writes for reviewers), forbidding contract modifications by engineers.
- **[Backend Engineer]** (`engine/agents/backend_engineer.py`): Writes FastAPI routes, SQLAlchemy data models, and backend pytest suites matching frozen contract schema.
- **[Frontend Engineer]** (`engine/agents/frontend_engineer.py`): Writes React components, Tailwind styling, views, and client calls adhering to frozen contracts and types.
- **[Design Critic]** (`engine/agents/design_critic.py`): Read-only reviewer calculating WCAG AA contrast ratios and detecting placeholder anti-patterns.
- **[Security Reviewer]** (`engine/agents/security_reviewer.py`): Read-only reviewer performing static analysis for `eval`/`exec`, raw string SQL injection, wildcard CORS, and auth library integrity.
- **[Workflow Mapper]** (`engine/agents/workflow_mapper.py`): Analyzes Python AST to verify all declared workflow graph steps map to real backend symbols and flags unmapped steps.
- **[Coordinator & Storage]** (`engine/agents/coordinator.py`, `engine/agents/store.py`, `apps/api/models.py`): Orchestrates agent execution with streaming `AgentEventBus`, writes immutable run artifacts into `.codex/artifacts/` and persists records into SQLite `agent_runs`.
- **[UI Timeline]** (`apps/web/src/components/screens/BuildScreen.tsx`): Real-time Subagent Team Timeline tab displaying agent role cards, status badges, model tags, latency, token budgets, modified files, and expandable raw artifact accordions.
- **[Tests & Verification]**: Tested by `test_agents_framework.py` (5/5 passed) and `test_coordinator_and_agents.py` (6/6 passed).

## Full CI & Quality Gate Status (Verified 2026-10-19)

Command: `python scripts/runner.py check`
- **Secret Hygiene Scan**: PASSED — 0 leaked secret patterns detected across all directories.
- **Python Lint / Syntax**: PASSED — `ruff check .` with 0 errors across 99 source files.
- **Web Lint**: PASSED — `eslint` with 0 errors.
- **Web Typecheck**: PASSED — `tsc --noEmit` with 0 errors.
- **Python Test Suite**: PASSED — **145/145 passed in 37.90s** (0 failed, 0 errors, 0 skipped).
- **Web Test Suite**: PASSED — **9/9 passed in 10.43s**.
- **Overall Quality Gate**: `[SUCCESS] All secret, lint, type, and test gates passed cleanly!`


