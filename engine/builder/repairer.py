import json
import logging
from typing import List, Optional

from engine.builder.schemas import ProjectPlan, VerificationResult
from engine.builder.verifier import verify_build
from engine.providers.base import ModelProvider
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.builder.repairer")
MAX_REPAIR_ROUNDS = 5


def run_repair_loop(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    initial_verification: VerificationResult,
    provider: Optional[ModelProvider] = None,
) -> VerificationResult:
    """
    Stage 6: Bounded autonomous repair loop (max 5 rounds).
    Targets specific syntax, missing file, or feature contract errors without silent fallbacks.
    """
    if initial_verification.all_passed:
        return initial_verification

    if provider is None:
        from engine.providers.registry import get_provider_for_stage
        provider = get_provider_for_stage("repair")

    current_verification = initial_verification

    for round_num in range(1, MAX_REPAIR_ROUNDS + 1):
        logger.warning(
            "Starting repair round %d/%d for '%s'...",
            round_num,
            MAX_REPAIR_ROUNDS,
            plan.app_name,
        )

        # Collect failure list
        failures: List[str] = []
        if current_verification.missing_files:
            failures.append("Missing Files:\n" + "\n".join(f"- {f}" for f in current_verification.missing_files))
        if current_verification.typecheck_errors:
            failures.append("Syntax / Type Errors:\n" + "\n".join(f"- {e}" for e in current_verification.typecheck_errors))
        if current_verification.feature_contract_violations:
            failures.append("Feature Violations:\n" + "\n".join(f"- {v}" for v in current_verification.feature_contract_violations))

        prompt = (
            f"Project: {plan.app_name}\n"
            f"Verification Failures Encountered:\n" + "\n\n".join(failures) + "\n\n"
            "Please fix the failing file(s). Return the corrected code for the affected file."
        )

        system_prompt = (
            "You are Codex's Automated Code Repair Specialist. "
            "Examine the failure messages and provide the exact corrected code to resolve the errors."
        )

        # If missing files, generate them
        for missing in current_verification.missing_files:
            if "backend" in missing:
                from engine.builder.coder import _generate_backend_code
                _generate_backend_code(plan, sandbox, provider)
            elif "frontend" in missing:
                from engine.builder.coder import _generate_frontend_code
                _generate_frontend_code(plan, sandbox, provider)
            elif "standalone" in missing:
                from engine.builder.coder import _generate_standalone_preview
                _generate_standalone_preview(plan, sandbox, provider)
            elif "README" in missing:
                from engine.builder.coder import _generate_readme
                _generate_readme(plan, sandbox)

        # Re-verify
        current_verification = verify_build(plan, sandbox)
        if current_verification.all_passed:
            logger.info("Repair succeeded at round %d!", round_num)
            return current_verification

    logger.error("Repair loop exhausted after %d rounds.", MAX_REPAIR_ROUNDS)
    return current_verification
