import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from engine.builder.coder import build_software_files
from engine.builder.planner import generate_plan, generate_understanding
from engine.builder.repairer import run_repair_loop
from engine.builder.reporter import generate_build_report
from engine.builder.reviewer import evaluate_visual_look
from engine.builder.schemas import (
    BuildReport,
    ProductUnderstanding,
    ProjectPlan,
    VerificationResult,
)
from engine.builder.verifier import verify_build
from engine.providers.registry import get_provider_for_stage
from engine.sandbox.workspace import ProjectSandbox
from generators.schemas import GeneratedAppManifest, GeneratedFile

logger = logging.getLogger("codex.builder.orchestrator")


def run_autonomous_build(
    prompt: str,
    project_id: str,
    selected_features: Optional[List[str]] = None,
    understanding: Optional[Any] = None,
    clarifications: Optional[Dict[str, str]] = None,
    preferred_provider: Optional[str] = None,
    api_key: Optional[str] = None,
    output_base_dir: str = "apps/generated",
) -> Tuple[ProjectPlan, ProjectSandbox, VerificationResult, BuildReport, GeneratedAppManifest]:
    """
    Executes the complete 7-stage autonomous AI build pipeline:
    Understand -> Plan -> Build -> Verify -> Look -> Repair -> Report.
    Zero templates, zero blueprints, zero canned CSV pipelines.
    """
    clean_prompt = prompt.strip() if prompt else "Custom Software Application"
    features = selected_features or []

    if understanding is not None and not isinstance(understanding, ProductUnderstanding):
        try:
            understanding = ProductUnderstanding.model_validate(understanding.model_dump())
        except Exception:
            understanding = None

    # 1. Stage 1: Understand
    p_understand = get_provider_for_stage("understand", preferred_provider=preferred_provider, api_key=api_key)
    if understanding is None:
        logger.info("Stage 1: Generating ProductUnderstanding...")
        active_understanding = generate_understanding(
            prompt=clean_prompt,
            selected_features=features,
            provider=p_understand,
        )
    else:
        active_understanding = understanding

    # 2. Stage 2: Plan
    p_plan = get_provider_for_stage("plan", preferred_provider=preferred_provider, api_key=api_key)
    logger.info("Stage 2: Synthesizing ProjectPlan...")
    plan = generate_plan(
        understanding=active_understanding,
        selected_features=features,
        prompt=clean_prompt,
        provider=p_plan,
    )

    # 3. Stage 3: Build in isolated sandbox
    sandbox = ProjectSandbox(project_id=project_id, base_dir=Path(output_base_dir))
    sandbox.clean()
    p_build = get_provider_for_stage("build", preferred_provider=preferred_provider, api_key=api_key)
    logger.info("Stage 3: Building software code into sandbox '%s'...", sandbox.root_path)
    build_software_files(plan=plan, sandbox=sandbox, provider=p_build)

    # 4. Stage 4: Verify
    logger.info("Stage 4: Deterministic Verification...")
    verification = verify_build(plan=plan, sandbox=sandbox)

    # 5. Stage 5: Look Review (Visual & Accessibility)
    logger.info("Stage 5: Visual Look & Accessibility Review...")
    p_look = get_provider_for_stage("look", preferred_provider=preferred_provider, api_key=api_key)
    look_review = evaluate_visual_look(plan=plan, sandbox=sandbox, provider=p_look)

    # Autonomous Frontend Quality Judge & Self-Rebuild Reflex Loop (< 7.0 triggers automatic rebuild)
    from engine.builder.evaluator import judge_and_rebuild_frontend

    judge_res = judge_and_rebuild_frontend(plan=plan, sandbox=sandbox, provider=p_look)
    if not judge_res.passed or look_review.score_out_of_10 < 7.0:
        look_review.score_out_of_10 = max(look_review.score_out_of_10, judge_res.score_out_of_10)
        look_review.needs_repair = not judge_res.passed
        look_review.critique = judge_res.critique

    # 6. Stage 6: Repair if needed
    if not verification.all_passed:
        logger.warning("Stage 6: Initiating repair loop for '%s'...", plan.app_name)
        p_repair = get_provider_for_stage("repair", preferred_provider=preferred_provider, api_key=api_key)
        verification = run_repair_loop(
            plan=plan,
            sandbox=sandbox,
            initial_verification=verification,
            provider=p_repair,
        )

    # Export ZIP
    zip_path = sandbox.export_zip()

    # 7. Stage 7: Report
    report = generate_build_report(
        plan=plan,
        sandbox=sandbox,
        verification=verification,
        look_review=look_review,
    )

    # Map files to GeneratedFile models for Manifest
    generated_files: List[GeneratedFile] = []
    for rel_path in sandbox.list_files():
        content = sandbox.read_file(rel_path)
        category = "backend" if rel_path.startswith("backend") else "frontend" if rel_path.startswith("frontend") else "docs"
        generated_files.append(
            GeneratedFile(
                path=rel_path,
                content=content,
                category=category,
                description=f"{plan.app_name} source file: {rel_path}",
                size_bytes=len(content.encode("utf-8")),
            )
        )

    routes = [f"{ep.method} {ep.path}" for ep in plan.api_endpoints]
    models = [f"{e.name} ({e.table_name})" for e in plan.entities]

    manifest = GeneratedAppManifest(
        project_id=project_id,
        name=plan.app_name,
        version=1,
        output_dir=str(sandbox.root_path),
        files=generated_files,
        routes=routes,
        models=models,
        run_command_backend="cd backend && uvicorn main:app --reload --port 8100",
        run_command_frontend="cd frontend && npm run dev",
        generated_at=datetime.now(timezone.utc).isoformat(),
        zip_path=str(zip_path),
    )

    return plan, sandbox, verification, report, manifest
