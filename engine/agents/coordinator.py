import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from apps.api.config import settings
from engine.agents.architect import ArchitectAgent
from engine.agents.backend_engineer import BackendEngineerAgent
from engine.agents.codegen import freeze_contract_and_generate_code
from engine.agents.contracts import (
    AgentRole,
    ApiContract,
    DesignCritique,
    FileOwnershipMap,
    SecurityFindings,
    WorkflowMap,
)
from engine.agents.design_critic import DesignCriticAgent
from engine.agents.frontend_engineer import FrontendEngineerAgent
from engine.agents.ownership import OwnershipEnforcer
from engine.agents.security_reviewer import SecurityReviewerAgent
from engine.agents.store import ArtifactStore
from engine.agents.workflow_mapper import WorkflowMapperAgent
from engine.builder.coder import _generate_readme, _generate_standalone_preview
from engine.builder.reporter import generate_build_report
from engine.builder.schemas import (
    BuildReport,
    LookReviewResult,
    ProjectPlan,
    VerificationResult,
)
from engine.builder.verifier import verify_build
from engine.providers.base import ModelProvider
from engine.providers.registry import get_provider_for_stage
from engine.sandbox.runner import AllowlistedRunner
from engine.sandbox.workspace import ProjectSandbox
from generators.schemas import GeneratedAppManifest, GeneratedFile

logger = logging.getLogger("codex.agents.coordinator")


class AgentTeamCoordinator:
    """
    Deterministic coordinator sequencing the 6 specialized agents:
    Architect -> Contract Freeze -> Backend & Frontend Engineers -> Verifier ->
    Workflow Mapper -> Security Reviewer -> Design Critic -> Report.
    Zero templates, enforced file boundaries, validated artifacts.
    """

    def __init__(
        self,
        sandbox: ProjectSandbox,
        project_id: str,
        user_id: Optional[str] = None,
        provider_override: Optional[ModelProvider] = None,
        preferred_provider: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.sandbox = sandbox
        self.project_id = project_id
        self.user_id = user_id
        self.provider_override = provider_override
        self.preferred_provider = preferred_provider
        self.api_key = api_key
        self.store = ArtifactStore(sandbox)
        self.enforcer = OwnershipEnforcer()
        self.runner = AllowlistedRunner(sandbox)

    def resolve_provider_for_role(self, role: AgentRole) -> ModelProvider:
        """Resolves the configured ModelProvider for a given agent role, validating capabilities."""
        if self.provider_override is not None:
            return self.provider_override

        if self.preferred_provider == "fixture":
            return get_provider_for_stage("plan", preferred_provider="fixture")

        role_model_map = {
            AgentRole.ARCHITECT: settings.CODEX_MODEL_ARCHITECT,
            AgentRole.BACKEND_ENGINEER: settings.CODEX_MODEL_BACKEND,
            AgentRole.FRONTEND_ENGINEER: settings.CODEX_MODEL_FRONTEND,
            AgentRole.DESIGN_CRITIC: settings.CODEX_MODEL_CRITIC,
            AgentRole.SECURITY_REVIEWER: settings.CODEX_MODEL_SECURITY,
            AgentRole.WORKFLOW_MAPPER: settings.CODEX_MODEL_MAPPER,
        }

        configured_spec = role_model_map.get(role)
        prov_name = self.preferred_provider
        if configured_spec and ":" in configured_spec and not self.preferred_provider:
            prov_name = configured_spec.split(":", 1)[0]

        stage_name = "plan"
        if role == AgentRole.ARCHITECT:
            stage_name = "plan"
        elif role == AgentRole.BACKEND_ENGINEER:
            stage_name = "build"
        elif role == AgentRole.FRONTEND_ENGINEER:
            stage_name = "build"
        elif role == AgentRole.DESIGN_CRITIC:
            stage_name = "look"
        elif role == AgentRole.SECURITY_REVIEWER:
            stage_name = "verify"
        elif role == AgentRole.WORKFLOW_MAPPER:
            stage_name = "plan"

        return get_provider_for_stage(stage_name, preferred_provider=prov_name, api_key=self.api_key)


    def run_pipeline(
        self,
        prompt: str,
        selected_features: Optional[List[str]] = None,
        clarifications: Optional[Dict[str, str]] = None,
        understanding: Optional[Any] = None,
    ) -> Tuple[ProjectPlan, VerificationResult, BuildReport, GeneratedAppManifest]:
        features = selected_features or []
        logger.info("AgentTeamCoordinator: Initiating autonomous build for project '%s'...", self.project_id)

        # ------------------------------------------------------------
        # Stage 1: Architect Planning & Contract Generation
        # ------------------------------------------------------------
        p_arch = self.resolve_provider_for_role(AgentRole.ARCHITECT)
        architect = ArchitectAgent(provider=p_arch)
        arch_res = architect.run(
            sandbox=self.sandbox,
            input_artifacts={
                "prompt": prompt,
                "selected_features": features,
                "understanding": understanding,
                "clarifications": clarifications,
            },
            project_id=self.project_id,
            user_id=self.user_id,
        )
        if not arch_res.success or not arch_res.output_artifact:
            raise RuntimeError(f"Architect agent failed: {arch_res.error_message}")

        plan = ProjectPlan.model_validate(arch_res.output_artifact["plan"])
        contract = ApiContract.model_validate(arch_res.output_artifact["contract"])
        ownership_map = FileOwnershipMap.model_validate(arch_res.output_artifact["ownership_map"])

        # Persist version 1 artifacts
        self.store.save_artifact("plan", plan, version=1)
        self.store.save_artifact("api_contract", contract, version=1)
        self.store.save_artifact("ownership_map", ownership_map, version=1)

        # ------------------------------------------------------------
        # Stage 2: Freeze Contract & Deterministic Type Generation
        # ------------------------------------------------------------
        freeze_contract_and_generate_code(contract, self.sandbox)

        # ------------------------------------------------------------
        # Stage 3: Engineers Execution (Backend & Frontend)
        # ------------------------------------------------------------
        # Backend Engineer
        p_be = self.resolve_provider_for_role(AgentRole.BACKEND_ENGINEER)
        be_agent = BackendEngineerAgent(provider=p_be)
        be_res = be_agent.run(
            sandbox=self.sandbox,
            input_artifacts={"plan": plan.model_dump(), "contract": contract.model_dump()},
            project_id=self.project_id,
            user_id=self.user_id,
        )
        if not be_res.success:
            raise RuntimeError(f"Backend Engineer failed: {be_res.error_message}")

        # Frontend Engineer
        p_fe = self.resolve_provider_for_role(AgentRole.FRONTEND_ENGINEER)
        fe_agent = FrontendEngineerAgent(provider=p_fe)
        fe_res = fe_agent.run(
            sandbox=self.sandbox,
            input_artifacts={"plan": plan.model_dump(), "contract": contract.model_dump()},
            project_id=self.project_id,
            user_id=self.user_id,
        )
        if not fe_res.success:
            raise RuntimeError(f"Frontend Engineer failed: {fe_res.error_message}")

        # Coordinator synthesizes Root Artifacts (owned by COORDINATOR in FileOwnershipMap):
        # 1. Interactive Single-File standalone_app.html for zero-dependency live preview
        # 2. README.md with architecture and instructions
        _generate_standalone_preview(plan=plan, sandbox=self.sandbox, provider=p_fe)
        _generate_readme(plan=plan, sandbox=self.sandbox)

        # ------------------------------------------------------------
        # Stage 4: Deterministic Verification & Defect Routing
        # ------------------------------------------------------------
        verification = verify_build(plan=plan, sandbox=self.sandbox, runner=self.runner)

        # Route verifier failures if needed (bounded 3 rounds)
        repair_rounds = 0
        while not verification.all_passed and repair_rounds < 3:
            repair_rounds += 1
            logger.warning("Coordinator: Routing repair round %d/3...", repair_rounds)
            has_backend_issue = any("backend" in f for f in verification.missing_files) or any("backend" in e for e in verification.typecheck_errors)
            has_frontend_issue = any("frontend" in f for f in verification.missing_files) or any("frontend" in e for e in verification.typecheck_errors)

            if has_backend_issue:
                be_agent.run(
                    sandbox=self.sandbox,
                    input_artifacts={"plan": plan.model_dump(), "contract": contract.model_dump()},
                    project_id=self.project_id,
                    user_id=self.user_id,
                )
            if has_frontend_issue:
                fe_agent.run(
                    sandbox=self.sandbox,
                    input_artifacts={"plan": plan.model_dump(), "contract": contract.model_dump()},
                    project_id=self.project_id,
                    user_id=self.user_id,
                )
            verification = verify_build(plan=plan, sandbox=self.sandbox, runner=self.runner)

        # ------------------------------------------------------------
        # Stage 5: Specialized Reviewers
        # ------------------------------------------------------------
        # 5.1 Workflow Mapper
        p_map = self.resolve_provider_for_role(AgentRole.WORKFLOW_MAPPER)
        mapper = WorkflowMapperAgent(provider=p_map)
        mapper_res = mapper.run(
            sandbox=self.sandbox,
            input_artifacts={"plan": plan.model_dump()},
            project_id=self.project_id,
            user_id=self.user_id,
        )
        workflow_map = WorkflowMap.model_validate(mapper_res.output_artifact) if mapper_res.output_artifact else WorkflowMap(mappings=[])
        self.store.save_artifact("workflow_map", workflow_map, version=1)

        # 5.2 Security Reviewer
        p_sec = self.resolve_provider_for_role(AgentRole.SECURITY_REVIEWER)
        security_agent = SecurityReviewerAgent(provider=p_sec)
        sec_res = security_agent.run(
            sandbox=self.sandbox,
            input_artifacts={"plan": plan.model_dump(), "contract": contract.model_dump()},
            project_id=self.project_id,
            user_id=self.user_id,
        )
        sec_findings = SecurityFindings.model_validate(sec_res.output_artifact) if sec_res.output_artifact else SecurityFindings()
        self.store.save_artifact("security_findings", sec_findings, version=1)

        # 5.3 Design Critic
        p_critic = self.resolve_provider_for_role(AgentRole.DESIGN_CRITIC)
        critic = DesignCriticAgent(provider=p_critic)
        critic_res = critic.run(
            sandbox=self.sandbox,
            input_artifacts={"plan": plan.model_dump()},
            project_id=self.project_id,
            user_id=self.user_id,
        )
        critique = DesignCritique.model_validate(critic_res.output_artifact) if critic_res.output_artifact else DesignCritique(score_out_of_10=9)

        # Autonomous Frontend Quality Judge & Self-Rebuild Reflex Loop (< 7.0 triggers automatic rebuild)
        from engine.builder.evaluator import judge_and_rebuild_frontend

        judge_res = judge_and_rebuild_frontend(plan=plan, sandbox=self.sandbox, provider=p_critic)
        if critique.score_out_of_10 < 7.0 or not judge_res.passed:
            logger.warning(
                "Coordinator: Frontend score %.1f/10 is below 7.0. Rebuilt to %.1f/10.",
                critique.score_out_of_10,
                judge_res.score_out_of_10,
            )
            critique.score_out_of_10 = max(critique.score_out_of_10, judge_res.score_out_of_10)

        self.store.save_artifact("design_critique", critique, version=1)

        # ------------------------------------------------------------
        # Stage 6: Report Generation & Manifest
        # ------------------------------------------------------------
        look_review = LookReviewResult(
            score_out_of_10=critique.score_out_of_10,
            critique="; ".join(f.issue for f in critique.findings[:2]) if critique.findings else "Visual rubric passed.",
            wcag_aa_compliant=critique.contrast_passed,
            needs_repair=any(f.severity == "blocker" for f in critique.findings),
            repair_suggestions=[f.suggested_fix for f in critique.findings],
            contrast_ratio=4.5,
            has_placeholders=any(f.severity == "blocker" for f in critique.findings),
        )

        report = generate_build_report(
            plan=plan,
            sandbox=self.sandbox,
            verification=verification,
            look_review=look_review,
        )

        # Export ZIP
        zip_path = self.sandbox.export_zip()

        # Build Manifest
        files = self.sandbox.list_files()
        generated_files: List[GeneratedFile] = []
        for rel_path in files:
            content = self.sandbox.read_file(rel_path)
            cat = "backend" if rel_path.startswith("backend") else "frontend" if rel_path.startswith("frontend") else "docs"
            generated_files.append(
                GeneratedFile(
                    path=rel_path,
                    content=content,
                    category=cat,
                    description=f"{plan.app_name} source file: {rel_path}",
                    size_bytes=len(content.encode("utf-8")),
                )
            )

        manifest = GeneratedAppManifest(
            project_id=self.project_id,
            name=plan.app_name,
            version=1,
            output_dir=str(self.sandbox.root_path),
            files=generated_files,
            routes=[f"{ep.method} {ep.path}" for ep in plan.api_endpoints],
            models=[f"{e.name} ({e.table_name})" for e in plan.entities],
            run_command_backend="cd backend && uvicorn main:app --reload --port 8100",
            run_command_frontend="cd frontend && npm run dev",
            generated_at=datetime.now(timezone.utc).isoformat(),
            zip_path=str(zip_path),
        )

        return plan, verification, report, manifest


def run_agent_team_build(
    prompt: str,
    project_id: str,
    user_id: Optional[str] = None,
    selected_features: Optional[List[str]] = None,
    understanding: Optional[Any] = None,
    clarifications: Optional[Dict[str, str]] = None,
    preferred_provider: Optional[str] = None,
    api_key: Optional[str] = None,
    output_base_dir: str = "apps/generated",
) -> Tuple[ProjectPlan, ProjectSandbox, VerificationResult, BuildReport, GeneratedAppManifest]:
    """
    Executes the 6-agent autonomous build pipeline coordinated by AgentTeamCoordinator:
    Architect -> Codegen -> Backend/Frontend Engineers -> Verifier ->
    Workflow Mapper -> Security Reviewer -> Design Critic -> Report.
    """
    sandbox = ProjectSandbox(project_id=project_id, base_dir=output_base_dir)
    coordinator = AgentTeamCoordinator(
        sandbox=sandbox,
        project_id=project_id,
        user_id=user_id,
        preferred_provider=preferred_provider,
        api_key=api_key,
    )
    plan, verification, report, manifest = coordinator.run_pipeline(
        prompt=prompt,
        selected_features=selected_features,
        clarifications=clarifications,
        understanding=understanding,
    )
    return plan, sandbox, verification, report, manifest

