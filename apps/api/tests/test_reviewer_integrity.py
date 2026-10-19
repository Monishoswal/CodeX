import pytest
from pathlib import Path
from engine.builder.reviewer import calculate_contrast_ratio, evaluate_visual_look
from engine.builder.schemas import DesignBrief, ProjectPlan
from engine.sandbox.workspace import ProjectSandbox


def test_calculate_contrast_ratio():
    """Verifies that WCAG contrast ratio calculations follow W3C formulas."""
    black_white = calculate_contrast_ratio("#000000", "#FFFFFF")
    assert black_white == 21.0

    same_color = calculate_contrast_ratio("#1E3A8A", "#1E3A8A")
    assert same_color == 1.0

    # High contrast navy on white
    navy_white = calculate_contrast_ratio("#0F172A", "#FFFFFF")
    assert navy_white >= 10.0


def test_evaluate_visual_look_detects_placeholders(tmp_path: Path):
    """Verifies that the reviewer flags placeholder anti-patterns in UI code."""
    sandbox = ProjectSandbox(project_id="test_visual_rev", base_dir=tmp_path)
    sandbox.clean()

    # Write code with placeholder text
    sandbox.write_file(
        "frontend/src/App.tsx",
        "export default function App() { return <div>Lorem ipsum dolor sit amet</div>; }",
    )

    plan = ProjectPlan(
        app_name="TestApp",
        tagline="Test Tagline",
        design_brief=DesignBrief(
            palette={
                "primary": "#1E3A8A",
                "accent": "#3B82F6",
                "surface": "#FFFFFF",
                "background": "#F8FAFC",
                "text": "#0F172A",
            }
        ),
    )

    result = evaluate_visual_look(plan, sandbox)
    assert result.has_placeholders is True
    assert result.score_out_of_10 < 9
    assert any("placeholder" in s.lower() for s in result.repair_suggestions)


def test_evaluate_visual_look_passes_on_clean_code(tmp_path: Path):
    """Verifies that clean code without placeholders and high contrast achieves top score."""
    sandbox = ProjectSandbox(project_id="test_clean_look", base_dir=tmp_path)
    sandbox.clean()

    sandbox.write_file(
        "frontend/src/App.tsx",
        "export default function App() { return <div className='flex flex-col md:grid'><h1>Habit Dashboard</h1></div>; }",
    )

    plan = ProjectPlan(
        app_name="HabitPulse",
        tagline="Build daily momentum",
        design_brief=DesignBrief(
            palette={
                "primary": "#059669",
                "accent": "#10B981",
                "surface": "#FFFFFF",
                "background": "#F0FDF4",
                "text": "#064E3B",
            }
        ),
    )

    result = evaluate_visual_look(plan, sandbox)
    assert result.has_placeholders is False
    assert result.wcag_aa_compliant is True
    assert result.score_out_of_10 >= 8
