# FEATURES AUDIT (MILESTONE F0)

Date: 2026-10-18
Workspace: Codex Platform / Ghostwriter Engine

---

## 1. VERIFICATION OF THE FIVE CODE FINDINGS

### Finding 1: Only 5 features are ever shown by design
- **Confirmed in `engine/recommender/engine.py`**:
  - Line 49: System prompt instructs: `"Propose exactly 5 high-value feature recommendations that are 100% specific to the user's project described in the prompt..."`
  - Line 65: Rejection rule requires: `if ai_res.recommendations and len(ai_res.recommendations) >= 4:`
  - Lines 90–190: Built-in deterministic habit branch returns a hardcoded list of exactly 5 items (`feat-rejected-audit`, `feat-trend-viz`, `feat-streak-freeze`, `feat-completion-score`, `feat-webhook-alerts`).
  - Lines 195–387: Built-in deterministic generic branch returns a hardcoded list of exactly 5 items (`feat-rejected-audit`, `feat-trend-viz`, `feat-duplicate-detection`, `feat-currency-normalization`, `feat-webhook-trigger`).

### Finding 2: Failures are hidden with silent fallbacks
- **Confirmed in `engine/recommender/engine.py`**:
  - Lines 80–81: `except Exception: pass` completely silences any Gemini/model API failure and cascades directly into the hardcoded 5-item lists.
- **Confirmed in `RecommendationsScreen.tsx`**:
  - Previous implementation caught errors and rendered local canned lists, masking API or network failures from the user.

### Finding 3: Most toggles do nothing
- **Confirmed in `engine/recommender/engine.py` (`apply_decisions`)**:
  - Lines 407–418: Only two node types are modified:
    1. `output.report`: Sets `chart_type = "bar"` and `show_trend = True`.
    2. `validate.required_fields`: Sets `rejection_strategy = "drop"` and `record_rejections = True`.
  - Every other feature decision (`feat-streak-freeze`, `feat-completion-score`, `feat-duplicate-detection`, etc.) has **zero effect** on the generated workflow or application code.

### Finding 4: Features limited to 5 node types
- **Confirmed in `engine/recommender/engine.py`**:
  - Lines 56–58: Gemini prompt requires `node_mapping` to be strictly one of:
    `validate.required_fields`, `output.report`, `transform.filter`, `validate.type_check`, or `trigger.webhook`.
  - Real SaaS capabilities (user accounts, search, CSV export, dark mode, audit logs) could not be represented.

### Finding 5: Card-heavy UI
- **Confirmed in legacy `RecommendationsScreen.tsx`**:
  - Each item previously rendered large cards containing Title, 4-tier badges, Complexity ('S'|'M'|'L'), Rationale paragraphs, Risk lists, and tri-state buttons (Accept, Reject, Defer).
  - This has now been redesigned to the clean row anatomy with switches, presets, and `(i)` popovers.

---

## 2. INVENTORY OF HARDCODED FEATURE LISTS

| Location | List Type | Count | Fate in F1–F5 |
|---|---|---|---|
| `engine/recommender/engine.py:90-190` | Habit branch fallback | 5 items | **Removed**: Replaced by catalog queries |
| `engine/recommender/engine.py:195-387` | Generic fallback | 5 items | **Removed**: Replaced by catalog queries |
| `RecommendationsScreen.tsx` (legacy) | Fallback cards list | 5 items | **Replaced**: Grouped toggle UI with 65 catalog items |
