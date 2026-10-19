import ast
import logging
from typing import Any, Dict, List, Set

from engine.agents.base import BaseAgent
from engine.agents.contracts import AgentRole, WorkflowMap, WorkflowStepMapping
from engine.agents.tools import AgentToolContext
from engine.builder.schemas import ProjectPlan
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.agents.workflow_mapper")


class WorkflowMapperAgent(BaseAgent):
    """
    Workflow Mapper Agent: Performs AST code analysis of backend routers and services,
    mapping every workflow step and node in the graph to the implementing function and test.
    Never edits source code directly.
    """

    def __init__(self, provider: ModelProvider):
        super().__init__(role=AgentRole.WORKFLOW_MAPPER, provider=provider)

    def execute(self, tool_ctx: AgentToolContext, input_artifacts: Dict[str, Any]) -> Dict[str, Any]:
        plan_data = input_artifacts.get("plan", {})
        plan = ProjectPlan.model_validate(plan_data)

        logger.info("WorkflowMapperAgent: Indexing code and mapping workflows for '%s'...", plan.app_name)

        # 1. Build AST Code Index of backend functions and routes
        backend_functions: Dict[str, str] = {}  # symbol -> file
        main_py = "backend/main.py"
        if tool_ctx.file_exists(main_py):
            code = tool_ctx.read_file(main_py)
            try:
                tree = ast.parse(code)
                for ast_item in ast.walk(tree):
                    if isinstance(ast_item, ast.FunctionDef):
                        backend_functions[ast_item.name.lower()] = f"{main_py}:{ast_item.name}"
            except Exception as e:
                logger.warning("Could not parse %s: %s", main_py, e)

        # Index backend test functions
        test_functions: Set[str] = set()
        test_py = "backend/test_api.py"
        if tool_ctx.file_exists(test_py):
            code = tool_ctx.read_file(test_py)
            try:
                tree = ast.parse(code)
                for ast_item in ast.walk(tree):
                    if isinstance(ast_item, ast.FunctionDef) and ast_item.name.startswith("test_"):
                        test_functions.add(ast_item.name)
            except Exception:
                pass


        # 2. Map workflow steps and nodes
        mappings: List[WorkflowStepMapping] = []
        unmapped_steps: List[str] = []

        for wf in plan.workflows:
            # Check nodes if available, else steps
            if wf.nodes:
                for node in wf.nodes:
                    impl = node.implemented_by or ""
                    symbol = impl.split()[-1] if impl else node.label
                    clean_sym = symbol.strip("/").replace("/", "_").replace("{", "").replace("}", "").lower()

                    # Find matching function
                    matched_file = ""
                    matched_sym = ""
                    for fn_name, fn_loc in backend_functions.items():
                        if clean_sym in fn_name or fn_name in clean_sym or node.node_id.lower() in fn_name:
                            matched_file, matched_sym = fn_loc.split(":")
                            break

                    matched_test = next((t for t in test_functions if clean_sym in t or node.node_id.lower() in t), None)

                    if matched_file:
                        mappings.append(
                            WorkflowStepMapping(
                                step_id=node.node_id,
                                node_id=node.node_id,
                                implementing_file=matched_file,
                                implementing_symbol=matched_sym,
                                test_function=matched_test,
                                verified=True,
                            )
                        )
                    else:
                        unmapped_steps.append(f"{wf.name} -> {node.label} ({node.node_id})")
            else:
                for step in wf.steps:
                    clean_action = step.action.lower().replace("-", "_")
                    matched_file = ""
                    matched_sym = ""
                    for fn_name, fn_loc in backend_functions.items():
                        if clean_action in fn_name or fn_name in clean_action or step.step_id.lower() in fn_name:
                            matched_file, matched_sym = fn_loc.split(":")
                            break

                    matched_test = next((t for t in test_functions if clean_action in t or step.step_id.lower() in t), None)

                    if matched_file:
                        mappings.append(
                            WorkflowStepMapping(
                                step_id=step.step_id,
                                node_id=step.step_id,
                                implementing_file=matched_file,
                                implementing_symbol=matched_sym,
                                test_function=matched_test,
                                verified=True,
                            )
                        )
                    else:
                        unmapped_steps.append(f"{wf.name} -> {step.label} ({step.step_id})")

        workflow_map = WorkflowMap(
            mappings=mappings,
            unmapped_steps=unmapped_steps,
            orphan_functions=[],
        )
        return workflow_map.model_dump()
