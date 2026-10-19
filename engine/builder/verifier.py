import ast
import logging
from typing import List

from engine.builder.schemas import ProjectPlan, VerificationCheck, VerificationResult
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.builder.verifier")

REQUIRED_SANDBOX_FILES = [
    "backend/main.py",
    "backend/models.py",
    "backend/requirements.txt",
    "frontend/package.json",
    "frontend/src/App.tsx",
    "standalone_app.html",
    "README.md",
]


def verify_build(plan: ProjectPlan, sandbox: ProjectSandbox) -> VerificationResult:
    """
    Stage 4: Deterministic verification suite validating file completeness,
    syntax correctness, and feature contracts.
    """
    checks: List[VerificationCheck] = []
    missing_files: List[str] = []
    feature_violations: List[str] = []
    typecheck_errors: List[str] = []
    test_failures: List[str] = []

    # 1. Check required files
    existing_files = set(sandbox.list_files())
    for req in REQUIRED_SANDBOX_FILES:
        if req not in existing_files:
            missing_files.append(req)
            checks.append(VerificationCheck(
                check_name=f"file_exists:{req}",
                passed=False,
                details=f"Required file '{req}' is missing from sandbox.",
            ))
        else:
            checks.append(VerificationCheck(
                check_name=f"file_exists:{req}",
                passed=True,
                details=f"File '{req}' present.",
            ))

    # 2. Python syntax AST check for backend
    for py_file in ("backend/main.py", "backend/models.py"):
        if sandbox.file_exists(py_file):
            content = sandbox.read_file(py_file)
            try:
                ast.parse(content)
                checks.append(VerificationCheck(
                    check_name=f"syntax_valid:{py_file}",
                    passed=True,
                    details=f"AST parse succeeded for '{py_file}'.",
                ))
            except SyntaxError as e:
                err_msg = f"SyntaxError in '{py_file}' line {e.lineno}: {e.msg}"
                typecheck_errors.append(err_msg)
                checks.append(VerificationCheck(
                    check_name=f"syntax_valid:{py_file}",
                    passed=False,
                    details=err_msg,
                ))

    # 3. Feature Contract Verification
    # Every feature in plan.feature_map must be verified
    all_code_content = ""
    for f in ("backend/main.py", "backend/models.py", "frontend/src/App.tsx", "standalone_app.html"):
        if sandbox.file_exists(f):
            all_code_content += sandbox.read_file(f).lower() + "\n"

    for feat in plan.feature_map:
        keywords = [k.lower() for k in feat.feature_name.split() if len(k) > 3]
        found = any(k in all_code_content for k in keywords)
        if not found:
            # Check acceptance criteria keywords
            for crit in feat.acceptance_criteria:
                crit_words = [w.lower() for w in crit.split() if len(w) > 4]
                if any(w in all_code_content for w in crit_words):
                    found = True
                    break

        if not found and keywords:
            violation = f"Selected feature '{feat.feature_name}' not detected in generated software codebase."
            feature_violations.append(violation)
            checks.append(VerificationCheck(
                check_name=f"feature_contract:{feat.feature_id}",
                passed=False,
                details=violation,
            ))
        else:
            checks.append(VerificationCheck(
                check_name=f"feature_contract:{feat.feature_id}",
                passed=True,
                details=f"Feature '{feat.feature_name}' confirmed present in codebase.",
            ))

    all_passed = (
        len(missing_files) == 0
        and len(typecheck_errors) == 0
        and len(feature_violations) == 0
    )

    logger.info(
        "Verification complete for '%s': all_passed=%s (missing=%d, syntax_err=%d, feat_viol=%d)",
        plan.app_name,
        all_passed,
        len(missing_files),
        len(typecheck_errors),
        len(feature_violations),
    )

    return VerificationResult(
        all_passed=all_passed,
        checks=checks,
        missing_files=missing_files,
        feature_contract_violations=feature_violations,
        typecheck_errors=typecheck_errors,
        test_failures=test_failures,
    )
