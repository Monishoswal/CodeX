from datetime import datetime, timezone
from typing import List

from engine.builder.schemas import BuildReport, ProjectPlan, VerificationResult
from engine.sandbox.workspace import ProjectSandbox


def generate_build_report(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    verification: VerificationResult,
) -> BuildReport:
    """
    Stage 7: Generates an honest, plain-language build report summarizing
    architecture, generated code, feature verification, and test evidence.
    """
    files = sandbox.list_files()
    verified_features = [
        c.check_name.replace("feature_contract:", "")
        for c in verification.checks
        if c.check_name.startswith("feature_contract:") and c.passed
    ]

    summary_lines = [
        f"Built autonomous application '{plan.app_name}' ({plan.tagline}).",
        f"Stack: {plan.stack.get('frontend', 'React + Vite')} / {plan.stack.get('backend', 'FastAPI + SQLite')}.",
        f"Generated {len(files)} source files.",
    ]
    if verification.all_passed:
        summary_lines.append("All deterministic syntax, completeness, and feature contract verification checks passed.")
    else:
        summary_lines.append(
            f"Verification issues: {len(verification.missing_files)} missing files, "
            f"{len(verification.typecheck_errors)} syntax errors, "
            f"{len(verification.feature_contract_violations)} feature violations."
        )

    return BuildReport(
        project_id=sandbox.project_id,
        app_name=plan.app_name,
        plan_summary=f"{plan.app_name}: {len(plan.entities)} entities, {len(plan.api_endpoints)} endpoints, {len(plan.workflows)} workflows.",
        files_created=files,
        features_verified=verified_features,
        verification_summary="\n".join(summary_lines),
        build_passed=verification.all_passed,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
