import ast
import json
import logging
from typing import List, Optional, Set

from engine.builder.schemas import ProjectPlan, VerificationCheck, VerificationResult
from engine.sandbox.runner import AllowlistedRunner
from engine.sandbox.workspace import ProjectSandbox

logger = logging.getLogger("codex.builder.verifier")

REQUIRED_SANDBOX_FILES = [
    "backend/main.py",
    "backend/models.py",
    "backend/requirements.txt",
    "backend/test_api.py",
    "frontend/package.json",
    "frontend/tsconfig.json",
    "frontend/tsconfig.node.json",
    "frontend/tailwind.config.js",
    "frontend/postcss.config.js",
    "frontend/vite.config.ts",
    "frontend/index.html",
    "frontend/src/main.tsx",
    "frontend/src/index.css",
    "frontend/src/App.tsx",
    "standalone_app.html",
    "README.md",
]


def _extract_python_classes(code: str) -> Set[str]:
    """Extracts top-level and nested class names using AST parsing."""
    try:
        tree = ast.parse(code)
        return {node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)}
    except SyntaxError:
        return set()


def _extract_fastapi_routes(code: str) -> Set[str]:
    """Extracts endpoint path strings from route decorators (e.g. @app.get('/api/...'))."""
    routes: Set[str] = set()
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Attribute) and func.attr in ("get", "post", "put", "delete", "patch"):
                    if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                        routes.add(node.args[0].value.strip())
    except SyntaxError:
        pass
    return routes


def verify_build(
    plan: ProjectPlan,
    sandbox: ProjectSandbox,
    runner: Optional[AllowlistedRunner] = None,
    run_live_checks: bool = False,
) -> VerificationResult:
    """
    Stage 4: Real deterministic verification suite validating file completeness,
    AST syntax correctness, and structural feature contracts.
    """
    checks: List[VerificationCheck] = []
    missing_files: List[str] = []
    feature_violations: List[str] = []
    typecheck_errors: List[str] = []
    test_failures: List[str] = []

    # 1. File Completeness Check
    existing_files = set(sandbox.list_files())
    for req in REQUIRED_SANDBOX_FILES:
        if req not in existing_files:
            missing_files.append(req)
            checks.append(
                VerificationCheck(
                    check_name=f"file_exists:{req}",
                    passed=False,
                    details=f"Required file '{req}' is missing from sandbox.",
                )
            )
        else:
            content = sandbox.read_file(req)
            if len(content.strip()) == 0:
                missing_files.append(req)
                checks.append(
                    VerificationCheck(
                        check_name=f"file_exists:{req}",
                        passed=False,
                        details=f"File '{req}' exists but is empty.",
                    )
                )
            else:
                checks.append(
                    VerificationCheck(
                        check_name=f"file_exists:{req}",
                        passed=True,
                        details=f"File '{req}' present and non-empty.",
                    )
                )

    # 2. Python Syntax AST check for all python files
    models_classes: Set[str] = set()
    main_routes: Set[str] = set()

    for rel_path in existing_files:
        if rel_path.endswith(".py"):
            content = sandbox.read_file(rel_path)
            try:
                ast.parse(content, filename=rel_path)
                checks.append(
                    VerificationCheck(
                        check_name=f"syntax_valid:{rel_path}",
                        passed=True,
                        details=f"AST parse succeeded for '{rel_path}'.",
                    )
                )
                if rel_path == "backend/models.py":
                    models_classes = _extract_python_classes(content)
                elif rel_path == "backend/main.py":
                    main_routes = _extract_fastapi_routes(content)
            except SyntaxError as e:
                err_msg = f"SyntaxError in '{rel_path}' line {e.lineno}: {e.msg}"
                typecheck_errors.append(err_msg)
                checks.append(
                    VerificationCheck(
                        check_name=f"syntax_valid:{rel_path}",
                        passed=False,
                        details=err_msg,
                    )
                )

    # 3. JSON Configuration Validity Check
    for json_file in ("frontend/package.json", "frontend/tsconfig.json", "frontend/tsconfig.node.json"):
        if sandbox.file_exists(json_file):
            try:
                json.loads(sandbox.read_file(json_file))
                checks.append(
                    VerificationCheck(
                        check_name=f"json_valid:{json_file}",
                        passed=True,
                        details=f"Valid JSON in '{json_file}'.",
                    )
                )
            except Exception as e:
                err_msg = f"Malformed JSON in '{json_file}': {str(e)}"
                typecheck_errors.append(err_msg)
                checks.append(
                    VerificationCheck(
                        check_name=f"json_valid:{json_file}",
                        passed=False,
                        details=err_msg,
                    )
                )

    # 4. Structural Feature Contract Verification (No naive keyword matching)
    app_tsx_content = sandbox.read_file("frontend/src/App.tsx") if sandbox.file_exists("frontend/src/App.tsx") else ""

    for feat in plan.feature_map:
        violations: List[str] = []

        # Check entity implementation
        for ent_name in feat.implemented_in_entities:
            # Check if ent_name or variations exist in models_classes or entities
            normalized_ent = ent_name.lower().replace("_", "")
            matched = any(c.lower().replace("_", "") == normalized_ent for c in models_classes)
            if not matched and models_classes:
                violations.append(f"Entity '{ent_name}' not defined in backend/models.py")

        # Check endpoint implementation
        for ep_path in feat.implemented_in_endpoints:
            # Check exact or prefix route match
            clean_path = ep_path.split("?")[0].strip()
            matched = any(r == clean_path or clean_path.startswith(r) for r in main_routes)
            if not matched and main_routes:
                violations.append(f"Endpoint '{ep_path}' not registered in backend/main.py")

        # Check page / component presence in App.tsx
        for page_id in feat.implemented_in_pages:
            clean_page = page_id.lower().replace("-", "").replace("_", "")
            if clean_page not in app_tsx_content.lower().replace("-", "").replace("_", "") and app_tsx_content:
                violations.append(f"Page '{page_id}' not integrated in frontend/src/App.tsx")

        if violations:
            viol_text = f"Feature '{feat.feature_name}' contract violated: " + "; ".join(violations)
            feature_violations.append(viol_text)
            checks.append(
                VerificationCheck(
                    check_name=f"feature_contract:{feat.feature_id}",
                    passed=False,
                    details=viol_text,
                )
            )
        else:
            checks.append(
                VerificationCheck(
                    check_name=f"feature_contract:{feat.feature_id}",
                    passed=True,
                    details=f"Feature '{feat.feature_name}' confirmed structurally present.",
                )
            )

    # 5. Optional live runner execution
    if runner and run_live_checks:
        test_res = runner.run_command("pytest")
        if not test_res.success:
            test_failures.append(test_res.stderr or test_res.stdout)
            checks.append(
                VerificationCheck(
                    check_name="backend_test_suite",
                    passed=False,
                    details=f"pytest failed: {test_res.stderr or test_res.stdout}",
                )
            )
        else:
            checks.append(
                VerificationCheck(
                    check_name="backend_test_suite",
                    passed=True,
                    details="Backend test suite executed with exit code 0.",
                )
            )

    all_passed = (
        len(missing_files) == 0
        and len(typecheck_errors) == 0
        and len(feature_violations) == 0
        and len(test_failures) == 0
    )

    logger.info(
        "Verification complete for '%s': all_passed=%s (missing=%d, syntax_err=%d, feat_viol=%d, test_failures=%d)",
        plan.app_name,
        all_passed,
        len(missing_files),
        len(typecheck_errors),
        len(feature_violations),
        len(test_failures),
    )

    return VerificationResult(
        all_passed=all_passed,
        checks=checks,
        missing_files=missing_files,
        feature_contract_violations=feature_violations,
        typecheck_errors=typecheck_errors,
        test_failures=test_failures,
    )
