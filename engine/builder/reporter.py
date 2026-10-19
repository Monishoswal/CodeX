from datetime import datetime, timezone
from typing import List, Optional

from engine.builder.schemas import (
    BuildReport,
    FeatureReportItem,
    FeatureStatus,
    LookReviewResult,
    ProjectPlan,
    VerificationResult,
)
from engine.sandbox.workspace import ProjectSandbox


def generate_build_report(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    verification: VerificationResult,
    look_review: Optional[LookReviewResult] = None,
) -> BuildReport:
    """
    Stage 7: Generates an honest, plain-language build report summarizing
    architecture, generated code, feature verification, look review, and test evidence.
    """
    files = sandbox.list_files()
    verified_features = [
        c.check_name.replace("feature_contract:", "")
        for c in verification.checks
        if c.check_name.startswith("feature_contract:") and c.passed
    ]

    feature_statuses: List[FeatureReportItem] = []
    for f in plan.feature_map:
        violations = [v for v in verification.feature_contract_violations if f.feature_id in v or f.feature_name in v]
        if violations:
            st = FeatureStatus.NOT_BUILT
            details = "; ".join(violations)
        elif not verification.all_passed or verification.test_failures:
            st = FeatureStatus.BUILT_UNTESTED
            details = "Code artifacts and contracts exist, but test suite has failures or was not run."
        else:
            st = FeatureStatus.WORKING
            details = "Feature artifacts generated and contract verification checks passed."

        feature_statuses.append(
            FeatureReportItem(
                feature_id=f.feature_id,
                feature_name=f.feature_name,
                status=st,
                details=details,
            )
        )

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

    if look_review is not None:
        summary_lines.append(
            f"Look Review: Score {look_review.score_out_of_10}/10. "
            f"WCAG AA Contrast: {'Pass' if look_review.wcag_aa_compliant else 'Needs adjustment'} ({look_review.contrast_ratio}:1). "
            f"Placeholders: {'Detected' if look_review.has_placeholders else 'Zero detected'}."
        )

    return BuildReport(
        project_id=sandbox.project_id,
        app_name=plan.app_name,
        plan_summary=f"{plan.app_name}: {len(plan.entities)} entities, {len(plan.api_endpoints)} endpoints, {len(plan.workflows)} workflows.",
        files_created=files,
        features_verified=verified_features,
        feature_statuses=feature_statuses,
        verification_summary="\n".join(summary_lines),
        build_passed=verification.all_passed,
        created_at=datetime.now(timezone.utc).isoformat(),
        look_review=look_review,
    )
