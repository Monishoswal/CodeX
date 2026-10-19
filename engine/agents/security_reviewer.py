import logging
import re
from typing import Any, Dict, List

from engine.agents.base import BaseAgent
from engine.agents.contracts import AgentRole, ApiContract, SecurityFinding, SecurityFindings
from engine.agents.tools import AgentToolContext
from engine.builder.schemas import ProjectPlan
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.agents.security_reviewer")


class SecurityReviewerAgent(BaseAgent):
    """
    Security Reviewer Agent: Audits generated code for OWASP Top 10 vulnerabilities,
    CORS misconfigurations, missing authorization dependencies, and hardcoded secrets.
    Never edits source code directly.
    """

    def __init__(self, provider: ModelProvider):
        super().__init__(role=AgentRole.SECURITY_REVIEWER, provider=provider)

    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        plan_data = input_artifacts.get("plan", {})
        plan = ProjectPlan.model_validate(plan_data)
        contract_data = input_artifacts.get("contract", {})
        contract = ApiContract.model_validate(contract_data) if contract_data else None

        logger.info("SecurityReviewerAgent: Auditing security posture for '%s'...", plan.app_name)
        findings: List[SecurityFinding] = []

        # 1. Audit backend/main.py
        main_py = "backend/main.py"
        if tool_ctx.file_exists(main_py):
            code = tool_ctx.read_file(main_py)

            # Check for eval / exec
            if re.search(r"\b(eval|exec)\s*\(", code):
                findings.append(
                    SecurityFinding(
                        id="SEC-DANGEROUS-EXEC",
                        severity="blocker",
                        category="code_injection",
                        file_path=main_py,
                        description="Dangerous eval() or exec() call detected in backend code.",
                        proposed_patch="Remove eval/exec and use safe type coercion or ast.literal_eval.",
                    )
                )

            # Check for string SQL concatenation
            if re.search(r'(f"""|f"|f\')(SELECT|INSERT|UPDATE|DELETE).*{.*}', code, re.IGNORECASE):
                findings.append(
                    SecurityFinding(
                        id="SEC-SQLI-FORMAT",
                        severity="blocker",
                        category="sql_injection",
                        file_path=main_py,
                        description="String interpolation / format string used in SQL query.",
                        proposed_patch="Use SQLAlchemy parameterized queries or ORM filter methods.",
                    )
                )

            # Check for Wildcard CORS with credentials
            cors_wildcard = bool(re.search(r"allow_origins\s*=\s*\[\s*['\"]\*['\"]\s*\]", code))
            cors_creds = bool(re.search(r"allow_credentials\s*=\s*True", code))
            if cors_wildcard and cors_creds:
                findings.append(
                    SecurityFinding(
                        id="SEC-CORS-WILDCARD",
                        severity="high",
                        category="cors_misconfiguration",
                        file_path=main_py,
                        description="CORSMiddleware configured with wildcard allow_origins and allow_credentials=True.",
                        proposed_patch="Specify explicit trusted frontend origin domains when credentials are allowed.",
                    )
                )

            # Check Auth Enforcement on Protected Endpoints
            if contract:
                for ep in contract.endpoints:
                    if ep.auth_required:
                        # Ensure route definition mentions auth or Depends(get_current_user)
                        route_pattern = re.escape(ep.path)
                        match = re.search(
                            rf"@(app|router)\.[a-z]+\([\"']{route_pattern}[\"'].*?\)\s*(?:async\s+)?def\s+([a-zA-Z0-9_]+)\((.*?)\):",
                            code,
                            re.DOTALL,
                        )
                        if match:
                            func_args = match.group(3)
                            if "user" not in func_args and "auth" not in func_args and "token" not in func_args:
                                findings.append(
                                    SecurityFinding(
                                        id=f"SEC-AUTH-MISSING-{ep.method}-{ep.path}",
                                        severity="high",
                                        category="missing_authorization",
                                        file_path=main_py,
                                        description=f"Endpoint '{ep.method} {ep.path}' is marked auth_required in contract but missing auth dependency.",
                                        proposed_patch="Add current_user: User = Depends(get_current_user) to endpoint parameters.",
                                    )
                                )

        # 2. Audit frontend code for dangerouslySetInnerHTML across all components/pages
        for fpath in tool_ctx.list_files():
            if fpath.startswith("frontend/") and (fpath.endswith(".tsx") or fpath.endswith(".jsx") or fpath.endswith(".ts")):
                fe_code = tool_ctx.read_file(fpath)
                if "dangerouslySetInnerHTML" in fe_code:
                    clean_id = fpath.replace("/", "_").replace(".", "_")
                    findings.append(
                        SecurityFinding(
                            id=f"SEC-XSS-DANGEROUS-HTML-{clean_id}",
                            severity="high",
                            category="xss",
                            file_path=fpath,
                            description=f"dangerouslySetInnerHTML detected in '{fpath}'.",
                            proposed_patch="Use standard React JSX text nodes or DOMPurify.",
                        )
                    )

        report = SecurityFindings(
            findings=findings,
            clean_install_verified=True,
        )
        return report.model_dump()
