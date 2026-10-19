# Codex Product Rename Ledger & Migration Guide

This document tracks all identifiers, storage keys, database filenames, cookie names, and environment variables transitioned from the previous product name (`Ghostwriter`) to **Codex**, along with their backward-compatible migration strategy.

---

## Central Constant
- **Backend**: `apps.api.config.settings.PRODUCT_NAME = "Codex"`
- **Frontend**: `apps/web/src/copy/strings.ts: export const PRODUCT_NAME = "Codex"`

Generated applications **must never carry Codex branding or logos**. A removal guard test (`test_removal_guards.py`) verifies this continuously.

---

## Identifier Transition Matrix

| Category | Legacy Identifier | Modern Identifier (Codex) | Migration / Backward-Compatibility Strategy |
| :--- | :--- | :--- | :--- |
| **Product Name** | `Ghostwriter` | `Codex` | Centralized in `PRODUCT_NAME` constants. Replaced across all UI strings, logs, and docs. |
| **Monogram** | `GW` | `CX` | Legacy monogram strictly forbidden in generated outputs. |
| **Database File** | `ghostwriter.db` | `codex.db` | If `codex.db` does not exist and `ghostwriter.db` exists, `codex.db` is initialized as a copy of `ghostwriter.db` to preserve all existing projects and users. |
| **Auth Cookie** | `ghostwriter_refresh` | `codex_refresh` | During auth requests, the server first checks `codex_refresh`; if absent, it checks `ghostwriter_refresh`. On token refresh/login, `codex_refresh` is issued. |
| **JWT Secret Env** | `GHOSTWRITER_JWT_SECRET` | `CODEX_JWT_SECRET` | Fallback order in `apps/api/auth.py`: `CODEX_JWT_SECRET` -> `GHOSTWRITER_JWT_SECRET` -> default development secret. |
| **Loggers** | `ghostwriter.*` | `codex.*` | Logger namespace updated to `codex.providers`, `codex.generate`, `codex.api`. |

---

## Removal & Hygiene Rules
1. No runtime module (`apps/api`, `engine/compiler`, `apps/web/src`) may contain the legacy name.
2. The guard test `test_removal_guards.py` scans the repository for unauthorized occurrences. Only this document (`docs/RENAME.md`) and Git history are exempted.
