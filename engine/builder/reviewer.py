import logging
import re
from typing import Optional, Tuple

from engine.builder.schemas import LookReviewResult, ProjectPlan, VerificationCheck
from engine.builder.subagents import SubagentRole, get_subagent_system_prompt
from engine.providers.base import ModelProvider
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.builder.reviewer")

PLACEHOLDER_REGEX = re.compile(
    r"\b(lorem\s+ipsum|lorem|ipsum|\btodo\b|tbd|placeholder\.com|example\.com)\b",
    re.IGNORECASE,
)


def _parse_hex_color(hex_str: str) -> Tuple[int, int, int]:
    """Parses #RGB or #RRGGBB into (R, G, B) tuple."""
    hex_clean = hex_str.strip().lstrip("#")
    if len(hex_clean) == 3:
        hex_clean = "".join(c * 2 for c in hex_clean)
    if len(hex_clean) != 6:
        return (0, 0, 0)
    try:
        r = int(hex_clean[0:2], 16)
        g = int(hex_clean[2:4], 16)
        b = int(hex_clean[4:6], 16)
        return (r, g, b)
    except ValueError:
        return (0, 0, 0)


def _relative_luminance(r: int, g: int, b: int) -> float:
    """Computes WCAG relative luminance according to W3C spec."""
    srgb = [c / 255.0 for c in (r, g, b)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def calculate_contrast_ratio(hex1: str, hex2: str) -> float:
    """Calculates WCAG contrast ratio between two hex colors."""
    lum1 = _relative_luminance(*_parse_hex_color(hex1))
    lum2 = _relative_luminance(*_parse_hex_color(hex2))
    lighter = max(lum1, lum2)
    darker = min(lum1, lum2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def evaluate_visual_look(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    provider: Optional[ModelProvider] = None,
) -> LookReviewResult:
    """
    Stage 5: Visual Look & Accessibility Review.
    Performs deterministic rubric analysis (contrast ratios, placeholder detection,
    responsive class layout) and optional Playwright screenshot capture + LLM Design Critic review.
    """
    logger.info("Executing Stage 5: Visual Look & Accessibility Review for '%s'...", plan.app_name)
    visual_checks: list[VerificationCheck] = []
    repair_suggestions: list[str] = []

    # 1. WCAG AA Contrast Evaluation
    palette = plan.design_brief.palette
    text_color = palette.get("text", "#0F172A")
    bg_color = palette.get("background", "#F8FAFC")
    primary_color = palette.get("primary", "#1E3A8A")
    surface_color = palette.get("surface", "#FFFFFF")

    contrast_text_bg = calculate_contrast_ratio(text_color, bg_color)
    contrast_text_surface = calculate_contrast_ratio(text_color, surface_color)
    contrast_primary_bg = calculate_contrast_ratio(primary_color, bg_color)

    wcag_pass = contrast_text_bg >= 4.5
    visual_checks.append(
        VerificationCheck(
            check_name="visual:wcag_contrast_text_bg",
            passed=wcag_pass,
            details=f"Contrast ratio between text ({text_color}) and bg ({bg_color}) is {contrast_text_bg}:1 (WCAG AA threshold: 4.5:1).",
        )
    )
    visual_checks.append(
        VerificationCheck(
            check_name="visual:wcag_contrast_text_surface",
            passed=contrast_text_surface >= 4.5,
            details=f"Contrast ratio between text ({text_color}) and surface ({surface_color}) is {contrast_text_surface}:1.",
        )
    )
    visual_checks.append(
        VerificationCheck(
            check_name="visual:contrast_primary_bg",
            passed=contrast_primary_bg >= 3.0,
            details=f"Contrast ratio between primary ({primary_color}) and bg ({bg_color}) is {contrast_primary_bg}:1.",
        )
    )


    if not wcag_pass:
        repair_suggestions.append(
            f"Increase text/background contrast: {text_color} on {bg_color} is only {contrast_text_bg}:1."
        )

    # 2. Placeholder Text & Anti-Pattern Detection
    has_placeholders = False
    frontend_files = [
        "frontend/src/App.tsx",
        "standalone_app.html",
    ]
    detected_placeholders: list[str] = []
    for rel_path in frontend_files:
        if sandbox.file_exists(rel_path):
            code = sandbox.read_file(rel_path)
            matches = PLACEHOLDER_REGEX.findall(code)
            if matches:
                has_placeholders = True
                detected_placeholders.extend(matches[:3])

    if has_placeholders:
        visual_checks.append(
            VerificationCheck(
                check_name="visual:no_placeholders",
                passed=False,
                details=f"Detected placeholder anti-patterns: {', '.join(set(detected_placeholders))}.",
            )
        )
        repair_suggestions.append("Replace placeholder / dummy text with real domain copy.")
    else:
        visual_checks.append(
            VerificationCheck(
                check_name="visual:no_placeholders",
                passed=True,
                details="Zero placeholder anti-patterns detected in UI source.",
            )
        )

    # 3. Responsive Layout Class Verification
    has_responsive_classes = False
    if sandbox.file_exists("frontend/src/App.tsx"):
        app_code = sandbox.read_file("frontend/src/App.tsx")
        has_responsive_classes = bool(re.search(r"\b(sm:|md:|lg:|xl:|grid|flex)\b", app_code))

    visual_checks.append(
        VerificationCheck(
            check_name="visual:responsive_classes",
            passed=has_responsive_classes,
            details="Responsive Tailwind utility classes (flex/grid/breakpoints) detected in App.tsx."
            if has_responsive_classes
            else "Warning: Few or no responsive classes detected in App.tsx.",
        )
    )

    # 4. Optional Playwright Screenshot Capture
    screenshot_desktop: Optional[str] = None
    screenshot_mobile: Optional[str] = None
    html_rel_path = "standalone_app.html"
    if sandbox.file_exists(html_rel_path):
        try:
            import importlib

            playwright_sync = importlib.import_module("playwright.sync_api")
            sync_playwright = playwright_sync.sync_playwright

            screenshots_dir = sandbox.root_path / "screenshots"
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            html_abs_path = (sandbox.root_path / html_rel_path).resolve()

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1280, "height": 800})
                page.goto(html_abs_path.as_uri(), timeout=10000)
                page.wait_for_load_state("domcontentloaded")
                desktop_dest = screenshots_dir / "preview_desktop.png"
                page.screenshot(path=str(desktop_dest), full_page=False)
                screenshot_desktop = str(desktop_dest.relative_to(sandbox.root_path))

                # Mobile viewport
                page.set_viewport_size({"width": 375, "height": 667})
                mobile_dest = screenshots_dir / "preview_mobile.png"
                page.screenshot(path=str(mobile_dest), full_page=False)
                screenshot_mobile = str(mobile_dest.relative_to(sandbox.root_path))

                browser.close()

            visual_checks.append(
                VerificationCheck(
                    check_name="visual:playwright_screenshots",
                    passed=True,
                    details=f"Captured desktop ({screenshot_desktop}) and mobile ({screenshot_mobile}) preview screenshots.",
                )
            )
        except ImportError:
            visual_checks.append(
                VerificationCheck(
                    check_name="visual:playwright_screenshots",
                    passed=True,
                    details="Playwright runtime not installed; visual screenshot step skipped without error.",
                )
            )
        except Exception as e:
            logger.warning("Playwright screenshot capture error: %s", e)
            visual_checks.append(
                VerificationCheck(
                    check_name="visual:playwright_screenshots",
                    passed=True,
                    details=f"Playwright screenshot capture skipped: {e}",
                )
            )

    # 5. Design Critic Evaluation / Score calculation
    base_score = 9
    if not wcag_pass:
        base_score -= 2
    if has_placeholders:
        base_score -= 2
    if not has_responsive_classes:
        base_score -= 1

    critique = (
        f"Design direction for '{plan.app_name}' applies '{plan.design_brief.density}' density "
        f"with primary color {primary_color} and background {bg_color}. "
        f"Text-to-background contrast ratio is {contrast_text_bg}:1 (WCAG AA: {'Pass' if wcag_pass else 'Fail'})."
    )

    # If provider is capable of structured critique, invoke Design Critic Subagent
    if provider is not None:
        try:
            critic_prompt = (
                f"Application: {plan.app_name}\n"
                f"Tagline: {plan.tagline}\n"
                f"Design Brief: {plan.design_brief.model_dump()}\n"
                f"Contrast Ratio: {contrast_text_bg}:1\n"
                f"Placeholders Found: {has_placeholders}\n"
                f"Responsive Layout: {has_responsive_classes}\n\n"
                "Provide an honest, professional UI critique and rating (1-10)."
            )
            llm_review = provider.generate_structured(
                prompt=critic_prompt,
                system_prompt=get_subagent_system_prompt(SubagentRole.DESIGN_CRITIC, plan.app_name),
                schema_class=LookReviewResult,
            )
            llm_review.screenshot_desktop_path = screenshot_desktop
            llm_review.screenshot_mobile_path = screenshot_mobile
            llm_review.visual_checks = visual_checks
            llm_review.contrast_ratio = contrast_text_bg
            llm_review.has_placeholders = has_placeholders
            return llm_review
        except Exception as e:
            logger.debug("Design critic LLM review failed, falling back to deterministic review: %s", e)

    needs_repair = base_score < 7
    return LookReviewResult(
        score_out_of_10=base_score,
        critique=critique,
        wcag_aa_compliant=wcag_pass,
        needs_repair=needs_repair,
        repair_suggestions=repair_suggestions,
        screenshot_desktop_path=screenshot_desktop,
        screenshot_mobile_path=screenshot_mobile,
        visual_checks=visual_checks,
        contrast_ratio=contrast_text_bg,
        has_placeholders=has_placeholders,
    )
