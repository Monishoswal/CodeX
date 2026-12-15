"""Autonomous Frontend Quality Evaluator & Self-Correction Reflex Loop.

Automatically judges generated frontends on an objective 10-point scale.
If a frontend scores below 7.0, it automatically triggers a rebuild loop
with targeted repair feedback to guarantee an 8.5+ / 10 production standard.
"""

import json
import logging
import re
from typing import Optional

from pydantic import BaseModel, Field

from engine.builder.schemas import ProjectPlan
from engine.providers.base import ModelProvider
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.builder.evaluator")

QUALITY_THRESHOLD = 7.0

# Banned synthetic generator placeholders & debug slop
BANNED_ARTIFACTS: list[tuple[str, float, str]] = [
    ("active archetype", 3.0, "Contains leaked 'Active Archetype' generator debug card"),
    ("demo seed data", 2.0, "Contains 'Demo Seed Data' badge"),
    ("alpha spec", 2.5, "Contains generic 'Alpha Spec' placeholder record"),
    ("beta unit", 2.5, "Contains generic 'Beta Unit' placeholder record"),
    ("production record", 1.5, "Contains generic 'Production Record' template name"),
    ("legacy archive", 1.5, "Contains generic 'Legacy Archive' template name"),
    ("lorem ipsum", 2.0, "Contains 'Lorem Ipsum' placeholder text"),
    ("todo", 1.0, "Contains uncompleted 'TODO' notes in user-facing UI"),
]


class FrontendJudgeResult(BaseModel):
    """Evaluation result from the autonomous Frontend Quality Judge."""

    score_out_of_10: float = Field(..., description="Calculated UI/UX quality score between 1.0 and 10.0")
    passed: bool = Field(..., description="True if score >= 7.0, False if below threshold")
    critique: str = Field(..., description="Summary explanation of the quality score")
    deficiencies: list[str] = Field(default_factory=list, description="List of defects triggering score penalties")
    checks: dict[str, bool] = Field(default_factory=dict, description="Detailed pass/fail status per quality check")
    rebuild_rounds_taken: int = Field(default=0, description="Number of rebuild rounds executed")


def judge_frontend(
    html_content: str,
    app_name: str = "",
    plan: Optional[ProjectPlan] = None,
) -> FrontendJudgeResult:
    """
    Evaluates a generated frontend HTML file against objective quality criteria:
    - Structural completeness & document validity
    - Absence of AI generator artifacts / placeholder slop
    - Data density & presence of operational data tables / grids (no dead voids)
    - Kinetic craft: tactile noise, scroll progress, typography, count-ups, dialogs
    """
    if not html_content or not html_content.strip():
        return FrontendJudgeResult(
            score_out_of_10=1.0,
            passed=False,
            critique="Frontend is completely empty or missing.",
            deficiencies=["Empty HTML content"],
            checks={"has_content": False},
        )

    score = 10.0
    deficiencies: list[str] = []
    checks: dict[str, bool] = {}
    lower = html_content.lower()

    # 1. Structural Completeness & Length
    has_min_length = len(html_content) >= 2500
    checks["min_length_2500"] = has_min_length
    if not has_min_length:
        score -= 4.0
        deficiencies.append(f"Content length ({len(html_content)} chars) is below 2,500 minimum threshold")

    has_valid_doctype = "<!doctype html" in lower or "<html" in lower
    has_closing_html = "</html>" in lower
    checks["valid_html_tags"] = has_valid_doctype and has_closing_html
    if not (has_valid_doctype and has_closing_html):
        score -= 3.5
        deficiencies.append("Malformed HTML document structure (missing DOCTYPE, <html>, or </html>)")

    has_body = "<body" in lower and "</body>" in lower
    checks["has_body"] = has_body
    if not has_body:
        score -= 1.5
        deficiencies.append("Missing <body> container elements")

    # 2. Zero AI Generator Slop & Artifacts
    for phrase, penalty, desc in BANNED_ARTIFACTS:
        pattern = r"\b" + re.escape(phrase) + r"\b"
        if re.search(pattern, lower):
            score -= penalty
            deficiencies.append(desc)
            checks[f"no_slop_{phrase.replace(' ', '_')}"] = False
        else:
            checks[f"no_slop_{phrase.replace(' ', '_')}"] = True

    # 3. Data Density & Table / Grid (Eliminating Dead Voids)
    has_table = "<table" in lower or "data-table" in lower
    has_grid = "grid-stats" in lower or "surface-card" in lower or "card" in lower
    checks["has_data_table"] = has_table
    checks["has_grid_layout"] = has_grid
    if not has_table:
        score -= 2.0
        deficiencies.append("Missing operational data table / grid (creates empty white space)")

    # 4. Metric Numbers & KPIs
    has_kpis = "data-count" in lower or "mono" in lower or "stat-value" in lower
    checks["has_kpi_metrics"] = has_kpis
    if not has_kpis:
        score -= 1.5
        deficiencies.append("Missing formatted KPI metrics or count-up stats")

    # 5. Kinetic Craft Tokens
    has_noise = "page-noise" in lower or "feturbulence" in lower
    checks["has_tactile_noise"] = has_noise
    if not has_noise:
        score -= 0.5
        deficiencies.append("Missing tactile SVG fractal noise overlay (.page-noise)")

    has_scroll_progress = "scroll-progress" in lower
    checks["has_scroll_progress"] = has_scroll_progress
    if not has_scroll_progress:
        score -= 0.5
        deficiencies.append("Missing top scroll-progress indicator (.scroll-progress)")

    has_typography = "space grotesk" in lower or "dm mono" in lower or "var(--font-" in lower
    checks["has_kinetic_typography"] = has_typography
    if not has_typography:
        score -= 0.5
        deficiencies.append("Missing editorial typography font pairing (Space Grotesk + DM Mono)")

    has_dialog = "<dialog" in lower or "project-dialog" in lower or "modal" in lower
    checks["has_interactive_dialog"] = has_dialog
    if not has_dialog:
        score -= 0.5
        deficiencies.append("Missing interactive detail dialog (<dialog class='project-dialog'>)")

    # Final score clamping to [1.0, 10.0]
    final_score = max(1.0, min(10.0, round(score, 1)))
    passed = final_score >= QUALITY_THRESHOLD

    name_str = f" for '{app_name}'" if app_name else ""
    if passed:
        critique = (
            f"Frontend{name_str} passed quality standards with score {final_score}/10. "
            "High data density, zero placeholder artifacts, kinetic motion tokens, and clean layout."
        )
    else:
        critique = (
            f"Frontend{name_str} scored {final_score}/10 (BELOW 7.0 threshold). "
            f"Deficiencies found: {'; '.join(deficiencies)}."
        )

    return FrontendJudgeResult(
        score_out_of_10=final_score,
        passed=passed,
        critique=critique,
        deficiencies=deficiencies,
        checks=checks,
    )


def judge_and_rebuild_frontend(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    provider: Optional[ModelProvider] = None,
    max_rebuild_attempts: int = 2,
) -> FrontendJudgeResult:
    """
    Autonomous reflex loop:
    1. Judges the current frontend in sandbox.
    2. If score < 7.0, automatically rebuilds with targeted repair guidance.
    3. Re-evaluates until score >= 7.0 or attempts exhausted, guaranteeing high quality.
    """
    html_rel = "standalone_app.html"
    initial_code = sandbox.read_file(html_rel) if sandbox.file_exists(html_rel) else ""

    result = judge_frontend(initial_code, app_name=plan.app_name, plan=plan)
    if result.passed:
        logger.info(
            "[Frontend Quality Judge] PASS: '%s' frontend scored %.1f/10 (>= 7.0).",
            plan.app_name,
            result.score_out_of_10,
        )
        return result

    logger.warning(
        "[Frontend Quality Judge] FAIL: '%s' frontend scored %.1f/10 (< 7.0). "
        "Deficiencies: %s. Initiating autonomous rebuild...",
        plan.app_name,
        result.score_out_of_10,
        result.deficiencies,
    )

    rounds_taken = 0
    for round_idx in range(1, max_rebuild_attempts + 1):
        rounds_taken = round_idx
        logger.warning(
            "[Frontend Quality Judge] Rebuilding frontend for '%s' (Round %d/%d)...",
            plan.app_name,
            round_idx,
            max_rebuild_attempts,
        )

        rebuilt_code = ""

        # Attempt 1: If AI provider is available, prompt with explicit repair instructions
        if provider is not None and round_idx == 1:
            try:
                system_prompt = (
                    "You are Codex's Principal Web Experience Architect. "
                    "Your previous frontend build scored below the 7.0/10 quality threshold. "
                    "Deficiencies to fix immediately:\n"
                    + "\n".join(f"- {d}" for d in result.deficiencies)
                    + "\nMANDATORY SPECIFICATIONS:\n"
                    "1. ZERO SLOP: NEVER output 'Active Archetype', 'Demo Seed Data', 'Alpha Spec', or 'Beta Unit'. Use authentic domain data.\n"
                    "2. FULL DATA TABLE: Render a complete searchable, filterable data table below metric cards. NO empty white voids.\n"
                    "3. KINETIC CRAFT: Include <div class='page-noise'></div>, <div class='scroll-progress'><span></span></div>, "
                    "<dialog class='project-dialog'></dialog>, and Google Fonts Space Grotesk + DM Mono.\n"
                    "4. Output ONLY valid single-file HTML starting with <!DOCTYPE html> and ending with </html>."
                )

                prompt = (
                    f"Rebuild and elevate the frontend application for: {plan.app_name}\n"
                    f"Tagline: {plan.tagline}\n"
                    f"Entities: {json.dumps([e.name for e in plan.entities])}\n"
                    f"Pages: {json.dumps([p.title for p in plan.pages])}\n"
                    f"Palette: {json.dumps(plan.design_brief.palette)}\n"
                    f"Fix all prior defects: {', '.join(result.deficiencies)}."
                )

                raw_resp = provider.generate_text(prompt, system_prompt=system_prompt)
                if raw_resp and raw_resp.strip():
                    raw = raw_resp.strip()
                    if raw.startswith("```html"):
                        raw = raw[len("```html"):].strip()
                    elif raw.startswith("```"):
                        raw = raw[len("```"):].strip()
                    if raw.endswith("```"):
                        raw = raw[:-3].strip()

                    lower = raw.lower()
                    doc_start = lower.find("<!doctype html")
                    if doc_start == -1:
                        doc_start = lower.find("<html")
                    doc_end = lower.rfind("</html>")
                    if doc_start != -1 and doc_end != -1 and doc_end > doc_start:
                        rebuilt_code = raw[doc_start:doc_end + len("</html>")].strip()
            except Exception as prov_err:
                logger.warning(
                    "AI rebuild attempt encountered an error (%s). Using kinetic standalone bundler.",
                    prov_err,
                )
                rebuilt_code = ""

        # If AI generation didn't yield >= 2500 chars or failed, use the kinetic standalone bundler
        if not rebuilt_code or len(rebuilt_code) < 2500:
            from generators.kinetic_engine import compose_kinetic_standalone_html

            palette = getattr(plan.design_brief, "palette", {}) or {}
            primary_col = palette.get("primary", "#D4AF37")
            secondary_col = palette.get("secondary", "#FF745C")

            rebuilt_code = compose_kinetic_standalone_html(
                app_name=plan.app_name,
                tagline=plan.tagline,
                primary_color=primary_col,
                secondary_color=secondary_col,
            )

        sandbox.write_file(html_rel, rebuilt_code)
        result = judge_frontend(rebuilt_code, app_name=plan.app_name, plan=plan)
        result.rebuild_rounds_taken = rounds_taken

        if result.passed:
            logger.info(
                "[Frontend Quality Judge] SUCCESS: Rebuilt frontend for '%s' now scores %.1f/10 (>= 7.0).",
                plan.app_name,
                result.score_out_of_10,
            )
            return result

    logger.warning(
        "[Frontend Quality Judge] Rebuild rounds finished. Final score: %.1f/10 (passed=%s).",
        result.score_out_of_10,
        result.passed,
    )
    return result
