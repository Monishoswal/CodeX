# CODEX G0 AUDIT: LET THE AI BUILD EVERYTHING

**Audit Date**: October 19, 2026  
**Git Checkpoint Tag**: `before-ai-builds`  
**Workspace**: `codex_platform`

---

## 1. Executive Summary & Verification of Section 1 Findings

We inspected the active codebase to confirm, refine, or correct each finding from Section 1:

| # | Item | Status | Detailed Evidence in Codebase |
|---|------|--------|------------------------------|
| 1 | **Final software is a template, not AI output** | **CONFIRMED** | `generators/templates/` contains 13 static files (`frontend_app.tsx`, `standalone_app.html`, `backend_main.py`, `backend_engine.py`, `backend_models.py`, `backend_requirements.txt`, `frontend_index.css`, `frontend_index.html`, `frontend_main.tsx`, `frontend_package.json`, `frontend_vite.config.ts`, `readme.md`). In `generators/templates/frontend_app.tsx`, hardcoded monthly data (`total_amount: 14250.00`), CSV tab navigation, `lastUploaded: 'monthly_sales.csv'`, and old `"GW"` logo monograms were present. In `generators/templates/backend_main.py`, the endpoint `POST /api/runs/upload` parses CSV text via `EmbeddedWorkflowEngine.execute(csv_text)` regardless of project domain. |
| 2 | **Selected features never reach the built software** | **CONFIRMED** | In `generators/app_generator.py` and `generators/backend_composer.py`, the generation was driven entirely by `AppBlueprint` and benchmark archetypes. `features` passed in `GenerateAppRequest` were ignored by the backend composer and template replacement logic. |
| 3 | **Workflow forced into CSV pipeline** | **CONFIRMED** | `engine/compiler/pipeline.py` contained fallback to `build_domain_workflow` in `domain_profiles.py` which generated 8 CSV-shaped node steps. In `_normalize_live_workflow()`, missing ports defaulted to Table types and fell back to static domain profiles upon errors. |
| 4 | **Canned "AI" answers & Silent Fallbacks** | **CONFIRMED** | `MockProvider` in `engine/compiler/providers.py` implemented `_generate_canonical_understanding` and `_generate_canonical_workflow`, routing via keyword matches in `domain_profiles.py` and `archetypes.py`. `apps/api/routes/compiler.py` and `BuildScreen.tsx` contained `provider: "mock"` defaults, and `try...except Exception` blocks silently caught failures and returned canned profiles instead of raising visible errors with Retry options. |
| 5 | **Keyword-based metadata guessing** | **CONFIRMED** | `deriveProjectMeta()` in `apps/web/src/stores/useProjectStore.ts` (lines 89–140) scanned prompt text for `"calendar"`, `"habit"`, `"fitness"`, `"task"`, `"expense"` and assigned canned names (`"TimeFlow Calendar & Reminders"`, `"Habit Tracker & Streak Analytics"`) and sample files (`"habit_checkins.csv"`, `"workout_logs.csv"`). |
| 6 | **State of recent additions** | **AUDITED** | - **Groq Provider**: Added to `_get_provider` in `apps/api/routes/compiler.py` via `OpenAICompatibleProvider`, but lacks models list validation, structured JSON capability matrix, rate limit backoff headers, and per-stage routing.<br>- **Motion Background**: Built in `apps/web/src/components/motion/KineticMeshBackground.tsx` using HTML5 Canvas & `framer-motion`. Canvas animation runs continuously and requires visibility pause, WCAG contrast verification, and FPS benchmarking.<br>- **Sign-up & Auth**: Exists in `SignInPage.tsx` and `apps/api/routes/auth.py`. Currently uses PBKDF2-HMAC-SHA256 instead of argon2id; password min-length is 8 instead of 10; missing common-password blacklist; refresh cookie is named `ghostwriter_refresh`.<br>- **Product Rename to Codex**: Frontend UI displays Codex, but legacy `ghostwriter` branding remains in backend loggers (`ghostwriter.providers`, `ghostwriter.generate`), database file (`ghostwriter.db`), cookie names, and docstrings.<br>- **Offline Mode Remnants**: Found in `BuildScreen.tsx` (`// Offline fallback`), `useProjectStore.ts` (`// Offline fallback below`), `AppBlueprint.auth.strategy = AuthStrategy.LOCAL_OFFLINE`, and `generators/frontend_composer.py`. |

---

## 2. Inventory of Components to Delete vs. Keep

### 2.1 Files and Directories to Delete in G1–G5
- **`generators/templates/`**: Delete all 13 files (`frontend_app.tsx`, `standalone_app.html`, `backend_main.py`, `backend_models.py`, `backend_engine.py`, etc.).
- **`generators/standalone_bundler.py`**: Delete (standalone single-file canned app bundler).
- **`generators/ui_kit/`**: Delete closed UI kit layouts (`layouts.tsx`, `shells.tsx`, `primitives.tsx`). Keep only accessibility/contrast utilities (`generators/design/contrast.py`).
- **`generators/blueprint/archetypes.py`**: Delete benchmark bundle generator and canned archetype tables.
- **`engine/compiler/domain_profiles.py`**: Delete keyword-matching domain profile definitions.
- **`MockProvider` canned generation**: Remove `_generate_canonical_understanding` and `_generate_canonical_workflow` from `engine/compiler/providers.py`. Move `MockProvider` strictly into test fixtures (`engine/tests/fixtures/`) as a test double replaying recorded responses.
- **Frontend keyword matchers**: Remove `deriveProjectMeta()` from `apps/web/src/stores/useProjectStore.ts`.
- **Silent Fallbacks & Offline Flags**: Remove `// Offline fallback` blocks in `BuildScreen.tsx` and `useProjectStore.ts`. Remove `provider: 'mock'` defaults.

### 2.2 Old 8-Node CSV Library Dependency Report
The files `engine/nodes/*` and `engine/registry.py` contain:
- `ingest.read_csv`
- `validate.required_fields`
- `validate.type_check`
- `transform.filter`
- `aggregate.monthly_totals`
- `quality.assert`
- `output.report`
- `output.export_csv`

**Dependencies in Codebase**:
1. `engine/compiler/validator.py`: Calls `NodeRegistry.get()` to validate node types.
2. `engine/executor.py`: `WorkflowExecutor` executes nodes in topological order using `NodeRegistry.get()`.
3. `apps/api/routes/runs.py` & `apps/api/routes/workflows.py`: Trigger `WorkflowExecutor.execute()`.
4. `engine/testing/runner.py`: Executes tests on workflows via `WorkflowExecutor`.
5. Unit tests: `engine/tests/test_nodes.py`, `engine/tests/test_executor.py`, `engine/tests/test_runs.py`.

**Recommendation & Question**:
Do NOT use `engine/nodes/*` or `engine/registry.py` anywhere in the compilation path (Stage 1 Understand, Stage 2 Plan, Stage 3 Build). As requested in Section 4, we ask the user whether to delete them completely or keep them as an isolated, optional utility library for genuine CSV-processing ideas.

---

## 3. Git Checkpoint Verification
- Git initialized in `codex_platform`.
- Untracked secrets verified: `.env` is confirmed ignored by `.gitignore` (`git check-ignore .env` exits 0).
- Baseline commit created: `checkpoint before-ai-builds: baseline snapshot before removing templates and canned workflows`.
- Checkpoint tag created: `before-ai-builds`.
