import json
import logging
from typing import Any, Dict, List, Optional

from engine.builder.schemas import ProductUnderstanding, ProjectPlan
from engine.providers.base import ModelProvider

logger = logging.getLogger("codex.builder.planner")


def generate_understanding(
    prompt: str,
    selected_features: Optional[List[str]] = None,
    attachments: Optional[List[Dict[str, Any]]] = None,
    provider: Optional[ModelProvider] = None,
) -> ProductUnderstanding:
    """
    Stage 1: Analyzes user's raw idea, attachments, and requested features to produce
    a comprehensive, domain-tailored ProductUnderstanding model.
    """
    if provider is None:
        from engine.providers.registry import get_provider_for_stage
        provider = get_provider_for_stage("understand")

    features_text = ""
    if selected_features:
        features_text = "\nSelected Features to Include:\n" + "\n".join(f"- {f}" for f in selected_features)

    attachments_text = ""
    if attachments:
        attachments_text = "\nAttached Resources/Data:\n" + "\n".join(
            f"- {a.get('filename')}: {a.get('description', '')}" for a in attachments
        )

    system_prompt = (
        "You are Codex's Chief Product Architect. "
        "Your mission is to understand the user's software idea deeply and decompose it into a structured "
        "ProductUnderstanding model.\n"
        "RULES:\n"
        "1. Tailor all objects, inputs, outputs, rules, and tone 100% to this specific product domain.\n"
        "2. NEVER default to generic CSV sales reports, monthly totals, or spreadsheet pipelines unless explicitly asked.\n"
        "3. Accurately categorize details as 'user_stated', 'assumption', or 'ai_recommendation'.\n"
        "4. If and only if critical ambiguities exist that materially alter the build, formulate up to 3 concise clarification questions."
    )

    full_prompt = f"Product Idea:\n{prompt.strip()}{features_text}{attachments_text}"

    logger.info("Executing Stage 1: Product Understanding with provider %s", provider.model_name)
    return provider.generate_structured(
        prompt=full_prompt,
        system_prompt=system_prompt,
        schema_class=ProductUnderstanding,
    )


def generate_plan(
    understanding: ProductUnderstanding,
    selected_features: Optional[List[str]] = None,
    prompt: str = "",
    provider: Optional[ModelProvider] = None,
) -> ProjectPlan:
    """
    Stage 2: Translates ProductUnderstanding into a complete, executable ProjectPlan
    (data model, API endpoints, pages, navigation, domain workflows, design brief, feature map).
    """
    if provider is None:
        from engine.providers.registry import get_provider_for_stage
        provider = get_provider_for_stage("plan")

    features_list = selected_features or []
    features_prompt = ""
    if features_list:
        features_prompt = (
            "CRITICAL REQUIREMENT - Every one of the following selected features MUST be mapped in feature_map "
            "and implemented across entities, API endpoints, and pages:\n"
            + "\n".join(f"- {f}" for f in features_list)
        )

    system_prompt = (
        "You are Codex's Principal Software Architect & Lead System Designer. "
        "Design a complete, production-grade ProjectPlan for this application.\n"
        "RULES:\n"
        "1. NO TEMPLATES. Design a bespoke schema, API, UI screens, and workflows purely tailored to this product.\n"
        "2. For workflows, create real business logic processes for this application (e.g. check-ins, reminders, "
        "progress calculation for a habit tracker; court availability, booking conflicts, confirmation for a booking app).\n"
        "3. Design a cohesive visual design brief: pick exact palette hex colors with high contrast, clean typography, "
        "and appropriate layout density.\n"
        "4. Feature Contract: Ensure every requested feature is explicitly mapped in feature_map with testable acceptance criteria."
    )

    plan_prompt = (
        f"Product Understanding:\n{json.dumps(understanding.model_dump(), indent=2)}\n\n"
        f"Original User Prompt: {prompt}\n\n"
        f"{features_prompt}"
    )

    logger.info("Executing Stage 2: Project Plan with provider %s", provider.model_name)
    return provider.generate_structured(
        prompt=plan_prompt,
        system_prompt=system_prompt,
        schema_class=ProjectPlan,
    )
