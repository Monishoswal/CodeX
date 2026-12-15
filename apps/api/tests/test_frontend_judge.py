from pathlib import Path

from engine.builder.evaluator import judge_and_rebuild_frontend, judge_frontend
from engine.builder.schemas import (
    DataEntity,
    DesignBrief,
    EntityField,
    PageSpec,
    ProjectPlan,
    WorkflowDefinition,
)
from engine.sandbox.workspace import ProjectSandbox


def _create_mock_plan(app_name: str = "Jewellery Shop Inventory Management") -> ProjectPlan:
    return ProjectPlan(
        app_name=app_name,
        tagline="Dedicated luxury jewellery shop inventory management and sales records",
        design_brief=DesignBrief(
            palette={"primary": "#D4AF37", "background": "#10110F", "text": "#F0F0E8", "surface": "#1C1F19"},
            typography={"heading": "Space Grotesk", "body": "Space Grotesk"},
            density="comfortable",
        ),
        entities=[
            DataEntity(
                name="JewelleryPiece",
                table_name="pieces",
                fields=[
                    EntityField(name="id", type="integer"),
                    EntityField(name="title", type="string"),
                    EntityField(name="valuation", type="currency"),
                    EntityField(name="status", type="string"),
                ],
            )
        ],
        pages=[
            PageSpec(
                id="overview",
                title="Piece Overview & KPIs",
                route="/",
                primary_job="View and manage fine jewelry inventory and appraisals",
            )
        ],
        api_endpoints=[],
        workflows=[
            WorkflowDefinition(
                id="wf_appraisal",
                name="Appraisal and Vault Intake",
                trigger="manual",
                description="Appraises precious gems and records security vault allocations",
                nodes=[],
                edges=[],
            )
        ],
    )


def test_judge_frontend_catches_slop_and_low_quality() -> None:
    slop_html = """
    <!DOCTYPE html>
    <html>
    <head><title>Low Quality App</title></head>
    <body>
      <div class="page-header">Demo Seed Data</div>
      <div class="surface-card">Active Archetype: Generic Workspace</div>
      <div>Shop Alpha Spec: 75</div>
      <div>Shop Beta Unit: 45</div>
    </body>
    </html>
    """
    result = judge_frontend(slop_html, app_name="Slop Test")
    assert result.passed is False
    assert result.score_out_of_10 < 7.0
    assert any("Active Archetype" in d for d in result.deficiencies)
    assert any("Demo Seed Data" in d for d in result.deficiencies)
    assert any("Alpha Spec" in d for d in result.deficiencies)


def test_judge_frontend_passes_kinetic_production_app() -> None:
    manifest_html_path = Path("apps/generated/jewellery_shop_inventory_management/standalone_app.html")
    if not manifest_html_path.exists():
        # Generate on the fly
        from engine.spec import NodeSpec, TriggerSpec, WorkflowSpec
        from generators.app_generator import AppGenerator
        wf = WorkflowSpec(
            id="jewellery_shop_test",
            name="Jewellery Shop Inventory Management",
            description="Dedicated luxury jewellery shop inventory management",
            trigger=TriggerSpec(id="t1", type="manual", config={}),
            nodes=[NodeSpec(id="n1", label="Piece", type="system", category="input")],
            edges=[],
        )
        manifest = AppGenerator.generate(wf, output_base_dir="apps/generated")
        html_code = Path(manifest.output_dir, "standalone_app.html").read_text(encoding="utf-8")
    else:
        html_code = manifest_html_path.read_text(encoding="utf-8")

    result = judge_frontend(html_code, app_name="Jewellery Shop Inventory Management")
    assert result.passed is True
    assert result.score_out_of_10 >= 8.5
    assert len(result.deficiencies) == 0


def test_autonomous_rebuild_loop_elevates_low_scoring_frontend(tmp_path: Path) -> None:
    sandbox = ProjectSandbox(project_id="test_rebuild_loop", base_dir=tmp_path)
    sandbox.clean()

    # Pre-seed a substandard, failing frontend (< 7.0)
    substandard_html = """
    <!DOCTYPE html>
    <html>
    <body>
      <div class="card">Active Archetype: Generic Workspace</div>
      <div>Demo Seed Data</div>
      <div>Alpha Spec</div>
    </body>
    </html>
    """
    sandbox.write_file("standalone_app.html", substandard_html)

    # Initial judgment fails
    initial_judge = judge_frontend(substandard_html)
    assert initial_judge.passed is False
    assert initial_judge.score_out_of_10 < 7.0

    # Run the autonomous judge and rebuild loop
    plan = _create_mock_plan()
    final_result = judge_and_rebuild_frontend(plan=plan, sandbox=sandbox)

    # Verify that it automatically rebuilt and now passes with >= 8.5 / 10
    assert final_result.passed is True
    assert final_result.score_out_of_10 >= 8.5
    assert final_result.rebuild_rounds_taken >= 1

    # Verify sandbox contains the rebuilt production code
    rebuilt_code = sandbox.read_file("standalone_app.html")
    assert "Active Archetype" not in rebuilt_code
    assert "Demo Seed Data" not in rebuilt_code
    assert "Alpha Spec" not in rebuilt_code
    assert "page-noise" in rebuilt_code
    assert "scroll-progress" in rebuilt_code
    assert "project-dialog" in rebuilt_code
