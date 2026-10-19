import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

logger = logging.getLogger("ghostwriter.generate")

from apps.api.database import SessionLocal
from apps.api.models import AdaptiveGenerationRecord
from apps.api.routes.compiler import _get_provider
from engine.compiler.providers import MockProvider, ModelProvider
from engine.compiler.schemas import ProductUnderstanding
from engine.spec import WorkflowSpec
from generators.app_generator import AppGenerator
from generators.blueprint.archetypes import resolve_benchmark_bundle
from generators.blueprint.compiler import (
    apply_natural_language_restyle,
    compile_adaptive_app,
)
from generators.blueprint.schemas import AppBlueprint
from generators.design.directions import (
    CURATED_DIRECTION_PROFILES,
    list_curated_directions,
)
from generators.design.fingerprint import compute_fingerprint, fingerprint_distance
from generators.design.schemas import DesignDirection
from generators.schemas import GeneratedAppManifest

router = APIRouter(prefix="/generate", tags=["generate"])


class GenerateAppRequest(BaseModel):
    workflow: WorkflowSpec
    direction_id: Optional[str] = None
    output_base_dir: str = "apps/generated"
    blueprint: Optional[AppBlueprint] = None
    project_id: Optional[str] = None
    provider: str = "gemini"
    api_key: Optional[str] = None
    prompt: Optional[str] = None
    understanding: Optional[ProductUnderstanding] = None
    clarifications: Optional[dict[str, str]] = None
    features: Optional[list[str]] = None


class RestyleAppRequest(BaseModel):
    project_id: str
    instruction: Optional[str] = None
    direction_id: Optional[str] = None
    output_base_dir: str = "apps/generated"


class RegenerateLookRequest(BaseModel):
    project_id: str
    output_base_dir: str = "apps/generated"


class RevertLookRequest(BaseModel):
    project_id: str
    output_base_dir: str = "apps/generated"


class PersistedAdaptiveStateResponse(BaseModel):
    project_id: str
    app_name: str
    version: int
    domain_analysis_json: str
    app_blueprint_json: str
    design_direction_json: str
    design_proposals_json: str
    design_history_json: str
    look_fingerprint_json: str
    updated_at: str


def _save_adaptive_record(
    manifest: GeneratedAppManifest,
    workflow: Optional[WorkflowSpec],
    history: list[dict[str, object]],
) -> None:
    if manifest.blueprint is None or manifest.design_direction is None:
        return
    fp = compute_fingerprint(
        manifest.blueprint.domain,
        manifest.blueprint,
        manifest.design_direction,
    )
    db = SessionLocal()
    try:
        rec = (
            db.query(AdaptiveGenerationRecord)
            .filter(AdaptiveGenerationRecord.project_id == manifest.project_id)
            .first()
        )
        now_iso = datetime.now(timezone.utc).isoformat()
        wf_json = json.dumps(workflow.model_dump()) if workflow else "{}"
        domain_json = json.dumps(manifest.blueprint.domain.model_dump())
        bp_json = json.dumps(manifest.blueprint.model_dump())
        dir_json = json.dumps(manifest.design_direction.model_dump())
        prop_json = json.dumps([d.model_dump() for d in manifest.direction_proposals])
        hist_json = json.dumps(history)
        fp_json = json.dumps(fp.model_dump())

        if rec is None:
            rec = AdaptiveGenerationRecord(
                project_id=manifest.project_id,
                app_name=manifest.name,
                version=manifest.version,
                workflow_json=wf_json,
                domain_analysis_json=domain_json,
                app_blueprint_json=bp_json,
                design_direction_json=dir_json,
                design_proposals_json=prop_json,
                design_history_json=hist_json,
                look_fingerprint_json=fp_json,
                updated_at=now_iso,
            )
            db.add(rec)
        else:
            rec.app_name = manifest.name
            rec.version = manifest.version
            if workflow is not None:
                rec.workflow_json = wf_json
            rec.domain_analysis_json = domain_json
            rec.app_blueprint_json = bp_json
            rec.design_direction_json = dir_json
            rec.design_proposals_json = prop_json
            rec.design_history_json = hist_json
            rec.look_fingerprint_json = fp_json
            rec.updated_at = now_iso
        db.commit()
    finally:
        db.close()


def _load_adaptive_record(project_id: str) -> AdaptiveGenerationRecord:
    db = SessionLocal()
    try:
        rec = (
            db.query(AdaptiveGenerationRecord)
            .filter(AdaptiveGenerationRecord.project_id == project_id)
            .first()
        )
        if rec is None:
            raise HTTPException(
                status_code=404,
                detail=f"Adaptive generation state for '{project_id}' not found.",
            )
        db.expunge(rec)
        return rec
    finally:
        db.close()


def synthesize_seed_data_for_blueprint(
    blueprint: AppBlueprint,
    base_data: Optional[dict[str, list[dict[str, Any]]]] = None,
) -> dict[str, list[dict[str, Any]]]:
    seed: dict[str, list[dict[str, Any]]] = dict(base_data or {})
    for entity in blueprint.entities:
        if entity.name not in seed or not seed[entity.name]:
            rows = []
            for i in range(1, 5):
                row: dict[str, Any] = {"id": f"{entity.name}_{i}"}
                for fld in entity.fields:
                    if fld.name == "id":
                        continue
                    fname_lower = fld.name.lower()
                    ftype = (
                        fld.field_type.value
                        if hasattr(fld.field_type, "value")
                        else str(fld.field_type)
                    )
                    if ftype in ("int", "integer"):
                        row[fld.name] = i * 15
                    elif ftype in ("float", "number"):
                        row[fld.name] = round(i * 24.5, 2)
                    elif ftype == "boolean":
                        row[fld.name] = i % 2 == 1
                    elif ftype == "date":
                        row[fld.name] = f"2026-10-{10 + i:02d}"
                    elif ftype == "datetime":
                        row[fld.name] = f"2026-10-{10 + i:02d}T09:30:00Z"
                    elif "status" in fname_lower:
                        statuses = ["Active", "Pending", "Completed", "Review"]
                        row[fld.name] = statuses[(i - 1) % len(statuses)]
                    elif "email" in fname_lower:
                        row[fld.name] = (
                            f"user{i}@{blueprint.app_name.lower().replace(' ', '')}.com"
                        )
                    else:
                        row[fld.name] = f"{fld.label or fld.name} #{i}"
                rows.append(row)
            seed[entity.name] = rows
    return seed


@router.post("", response_model=GeneratedAppManifest)
def api_generate_app(req: GenerateAppRequest) -> GeneratedAppManifest:
    try:
        # Build synthesis prompt from requirements, clarifications, and features
        prompt_parts: list[str] = []
        if req.prompt and req.prompt.strip():
            prompt_parts.append(f"Product Description: {req.prompt.strip()}")
        if req.understanding:
            u = req.understanding
            if u.goal:
                prompt_parts.append(f"Goal: {u.goal}")
            if u.summary:
                prompt_parts.append(f"Summary: {u.summary}")
            if u.target_users:
                prompt_parts.append(f"Target Users: {', '.join(u.target_users)}")
            if u.business_rules:
                rules_text = "\n".join(
                    f"- {r.title}: {r.description}" if r.description else f"- {r.title}"
                    for r in u.business_rules
                )
                prompt_parts.append(f"Business Rules:\n{rules_text}")
            if u.inputs:
                inputs_text = "\n".join(
                    f"- {i.title}: {i.description}" if i.description else f"- {i.title}"
                    for i in u.inputs
                )
                prompt_parts.append(f"Inputs:\n{inputs_text}")
            if u.outputs:
                outputs_text = "\n".join(
                    f"- {o.title}: {o.description}" if o.description else f"- {o.title}"
                    for o in u.outputs
                )
                prompt_parts.append(f"Outputs & Reports:\n{outputs_text}")
        if req.clarifications:
            c_lines = [f"- {q}: {a}" for q, a in req.clarifications.items()]
            prompt_parts.append("Confirmed Clarifications:\n" + "\n".join(c_lines))

        # Include enabled features
        all_features: list[str] = list(req.features or [])
        if req.project_id:
            try:
                from apps.api.routes.features import get_project_enabled_features
                from engine.features.catalog import FEATURE_CATALOG

                catalog_map = {f.id: f for f in FEATURE_CATALOG}
                for fid in get_project_enabled_features(req.project_id):
                    feat_item = catalog_map.get(fid)
                    feat_label = (
                        f"{feat_item.name} ({feat_item.summary})"
                        if feat_item
                        else fid
                    )
                    if feat_label not in all_features and fid not in all_features:
                        all_features.append(feat_label)
            except Exception:
                pass

        if all_features:
            prompt_parts.append(
                "Enabled Features:\n" + "\n".join(f"- {f}" for f in all_features)
            )

        user_raw_prompt = req.prompt or (req.understanding.goal if req.understanding else "") or ""
        is_explicit_csv = any(k in user_raw_prompt.lower() for k in ("csv", "sales table", "reconcil"))

        if req.workflow and (req.workflow.name or req.workflow.description):
            wf_str = f"{req.workflow.name} — {req.workflow.description}"
            # Only add workflow description if it does not leak unasked CSV terms
            if is_explicit_csv or ("csv" not in wf_str.lower() and "monthly total" not in wf_str.lower()):
                prompt_parts.append(f"Workflow Architecture: {wf_str}")

        search_hint = (
            "\n\n".join(prompt_parts)
            if prompt_parts
            else (user_raw_prompt or (req.workflow.name if req.workflow else "Custom Application"))
        )

        clean_prompt_lookup = (
            user_raw_prompt.strip()
            if user_raw_prompt.strip()
            else (req.workflow.name if req.workflow and req.workflow.name else "custom app")
        )

        provider: Optional[ModelProvider] = None
        try:
            provider = _get_provider(req.provider, req.api_key)
        except Exception:
            provider = None

        active_bp: Optional[AppBlueprint] = None
        chosen_dir: Optional[DesignDirection] = None
        proposals: Optional[list[DesignDirection]] = None

        if req.blueprint is not None:
            active_bp = req.blueprint
            bundle = resolve_benchmark_bundle(
                f"{active_bp.app_name} {active_bp.domain.product_kind} {active_bp.domain.primary_object} {clean_prompt_lookup}"
            )
            proposals = bundle.direction_proposals
            chosen_dir = bundle.primary_direction
        else:
            if provider is not None and not isinstance(provider, MockProvider):
                try:
                    compiled_bundle = compile_adaptive_app(
                        prompt=search_hint,
                        provider=provider,
                        max_retries=1,
                    )
                    active_bp = compiled_bundle.blueprint
                    chosen_dir = compiled_bundle.design_direction
                    proposals = compiled_bundle.direction_proposals
                except Exception as exc:
                    logger.warning("LLM compilation unavailable or rate-limited (%s). Falling back to archetype compiler.", exc)

            if active_bp is None or chosen_dir is None:
                bundle = resolve_benchmark_bundle(clean_prompt_lookup)
                active_bp = bundle.blueprint
                chosen_dir = bundle.primary_direction
                proposals = bundle.direction_proposals

        if req.direction_id:
            if proposals:
                for prop in proposals:
                    if prop.direction_id == req.direction_id:
                        chosen_dir = prop
                        break
            if chosen_dir is None and req.direction_id in CURATED_DIRECTION_PROFILES:
                chosen_dir = CURATED_DIRECTION_PROFILES[req.direction_id].direction.model_copy(
                    deep=True
                )

        bench_sample = resolve_benchmark_bundle(
            f"{active_bp.app_name} {active_bp.domain.product_kind} {active_bp.domain.primary_object}"
        ).sample_seed_data
        seed_data = synthesize_seed_data_for_blueprint(active_bp, bench_sample)

        name_to_use = (
            req.workflow.name
            if (req.workflow and req.workflow.name and req.workflow.name != "Custom Workflow")
            else active_bp.app_name
        )

        bespoke_html: Optional[str] = None
        bespoke_react_tsx: Optional[str] = None
        if provider is not None and not isinstance(provider, MockProvider):
            try:
                from generators.gemini_app_synthesizer import (
                    synthesize_bespoke_standalone_app_with_gemini,
                    synthesize_bespoke_react_app_with_gemini,
                )

                bespoke_html = synthesize_bespoke_standalone_app_with_gemini(
                    prompt=search_hint,
                    blueprint=active_bp,
                    direction=chosen_dir,
                    understanding=req.understanding,
                    clarifications=req.clarifications,
                    features=all_features,
                    provider=provider,
                )
            except Exception:
                pass

            try:
                from generators.gemini_app_synthesizer import (
                    synthesize_bespoke_react_app_with_gemini,
                )

                bespoke_react_tsx = synthesize_bespoke_react_app_with_gemini(
                    prompt=search_hint,
                    blueprint=active_bp,
                    direction=chosen_dir,
                    understanding=req.understanding,
                    clarifications=req.clarifications,
                    features=all_features,
                    provider=provider,
                )
            except Exception:
                pass

        manifest = AppGenerator.generate_from_blueprint(
            blueprint=active_bp,
            direction=chosen_dir,
            output_base_dir=req.output_base_dir,
            project_id_override=req.project_id,
            name_override=name_to_use,
            version=req.workflow.version if req.workflow else 1,
            workflow=req.workflow,
            sample_seed_data=seed_data,
            direction_proposals=proposals,
            custom_standalone_html=bespoke_html,
            custom_app_tsx=bespoke_react_tsx,
        )
        _save_adaptive_record(manifest=manifest, workflow=req.workflow, history=[])
        return manifest
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Code generation failed: {str(e)}") from e


@router.post("/restyle", response_model=GeneratedAppManifest)
def api_restyle_app(req: RestyleAppRequest) -> GeneratedAppManifest:
    rec = _load_adaptive_record(req.project_id)
    blueprint = AppBlueprint.model_validate(json.loads(rec.app_blueprint_json))
    current_dir = DesignDirection.model_validate(json.loads(rec.design_direction_json))
    proposals = [
        DesignDirection.model_validate(d) for d in json.loads(rec.design_proposals_json or "[]")
    ]
    history: list[dict[str, object]] = json.loads(rec.design_history_json or "[]")
    wf_raw = json.loads(rec.workflow_json or "{}")
    workflow = WorkflowSpec.model_validate(wf_raw) if wf_raw else None

    next_dir: Optional[DesignDirection] = None
    if req.direction_id:
        for p in proposals:
            if p.direction_id == req.direction_id:
                next_dir = p.model_copy(deep=True)
                break
        if next_dir is None and req.direction_id in CURATED_DIRECTION_PROFILES:
            next_dir = CURATED_DIRECTION_PROFILES[req.direction_id].direction.model_copy(deep=True)
        if next_dir is None:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown direction_id '{req.direction_id}'.",
            )
    elif req.instruction and req.instruction.strip():
        next_dir, _ = apply_natural_language_restyle(
            current_direction=current_dir,
            instruction=req.instruction.strip(),
            blueprint=blueprint,
        )
    else:
        raise HTTPException(
            status_code=400,
            detail="Either 'instruction' or 'direction_id' must be provided for restyling.",
        )

    history.append(current_dir.model_dump())
    manifest = AppGenerator.generate_from_blueprint(
        blueprint=blueprint,
        direction=next_dir,
        output_base_dir=req.output_base_dir,
        project_id_override=req.project_id,
        name_override=rec.app_name,
        version=rec.version,
        workflow=workflow,
        direction_proposals=proposals,
        previous_direction=current_dir,
        design_history_count=len(history),
        restyle_only=True,
    )
    _save_adaptive_record(manifest=manifest, workflow=workflow, history=history)
    return manifest


@router.post("/regenerate-look", response_model=GeneratedAppManifest)
def api_regenerate_look(req: RegenerateLookRequest) -> GeneratedAppManifest:
    rec = _load_adaptive_record(req.project_id)
    blueprint = AppBlueprint.model_validate(json.loads(rec.app_blueprint_json))
    current_dir = DesignDirection.model_validate(json.loads(rec.design_direction_json))
    proposals = [
        DesignDirection.model_validate(d) for d in json.loads(rec.design_proposals_json or "[]")
    ]
    history: list[dict[str, object]] = json.loads(rec.design_history_json or "[]")
    wf_raw = json.loads(rec.workflow_json or "{}")
    workflow = WorkflowSpec.model_validate(wf_raw) if wf_raw else None

    curr_fp = compute_fingerprint(blueprint.domain, blueprint, current_dir)
    candidates = [*proposals, *list_curated_directions()]
    next_dir = current_dir
    best_dist = -1
    for cand in candidates:
        if cand.direction_id == current_dir.direction_id:
            continue
        cand_fp = compute_fingerprint(blueprint.domain, blueprint, cand)
        dist = fingerprint_distance(curr_fp, cand_fp)
        if dist > best_dist:
            best_dist = dist
            next_dir = cand.model_copy(deep=True)
            if dist >= 3:
                break

    history.append(current_dir.model_dump())
    manifest = AppGenerator.generate_from_blueprint(
        blueprint=blueprint,
        direction=next_dir,
        output_base_dir=req.output_base_dir,
        project_id_override=req.project_id,
        name_override=rec.app_name,
        version=rec.version,
        workflow=workflow,
        direction_proposals=proposals,
        previous_direction=current_dir,
        design_history_count=len(history),
        restyle_only=True,
    )
    _save_adaptive_record(manifest=manifest, workflow=workflow, history=history)
    return manifest


@router.post("/revert-look", response_model=GeneratedAppManifest)
def api_revert_look(req: RevertLookRequest) -> GeneratedAppManifest:
    rec = _load_adaptive_record(req.project_id)
    blueprint = AppBlueprint.model_validate(json.loads(rec.app_blueprint_json))
    current_dir = DesignDirection.model_validate(json.loads(rec.design_direction_json))
    proposals = [
        DesignDirection.model_validate(d) for d in json.loads(rec.design_proposals_json or "[]")
    ]
    history: list[dict[str, object]] = json.loads(rec.design_history_json or "[]")
    if not history:
        raise HTTPException(
            status_code=400,
            detail="No previous design direction in history to revert to.",
        )

    restored_raw = history.pop()
    restored_dir = DesignDirection.model_validate(restored_raw)
    wf_raw = json.loads(rec.workflow_json or "{}")
    workflow = WorkflowSpec.model_validate(wf_raw) if wf_raw else None

    manifest = AppGenerator.generate_from_blueprint(
        blueprint=blueprint,
        direction=restored_dir,
        output_base_dir=req.output_base_dir,
        project_id_override=req.project_id,
        name_override=rec.app_name,
        version=rec.version,
        workflow=workflow,
        direction_proposals=proposals,
        previous_direction=current_dir,
        design_history_count=len(history),
        restyle_only=True,
    )
    _save_adaptive_record(manifest=manifest, workflow=workflow, history=history)
    return manifest


@router.get("/state/{project_id}", response_model=PersistedAdaptiveStateResponse)
def api_get_adaptive_state(project_id: str) -> PersistedAdaptiveStateResponse:
    rec = _load_adaptive_record(project_id)
    return PersistedAdaptiveStateResponse(
        project_id=rec.project_id,
        app_name=rec.app_name,
        version=rec.version,
        domain_analysis_json=rec.domain_analysis_json,
        app_blueprint_json=rec.app_blueprint_json,
        design_direction_json=rec.design_direction_json,
        design_proposals_json=rec.design_proposals_json,
        design_history_json=rec.design_history_json,
        look_fingerprint_json=rec.look_fingerprint_json,
        updated_at=rec.updated_at,
    )


@router.get("/export/{project_id}")
def api_export_app_zip(project_id: str) -> FileResponse:
    zip_path = Path("apps/generated") / f"{project_id}.zip"
    if not zip_path.exists():
        raise HTTPException(status_code=404, detail=f"Export for '{project_id}' not found.")

    return FileResponse(
        path=str(zip_path),
        filename=f"{project_id}.zip",
        media_type="application/zip",
    )


@router.get("/preview/{project_id}")
def api_preview_standalone_html(project_id: str) -> FileResponse:
    html_path = Path("apps/generated") / project_id / "standalone_app.html"
    if not html_path.exists():
        raise HTTPException(
            status_code=404, detail=f"Standalone HTML for '{project_id}' not found."
        )

    return FileResponse(
        path=str(html_path),
        media_type="text/html",
    )
