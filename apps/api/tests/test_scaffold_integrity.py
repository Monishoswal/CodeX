"""
Regression tests for Milestone R3: Frontend Scaffolding Integrity.
Asserts all scaffolding files are emitted and contain zero domain/product-specific text.
"""

import json
from pathlib import Path

from engine.builder.scaffold import (
    SCAFFOLD_FILES,
    emit_frontend_scaffold,
)
from engine.sandbox.workspace import ProjectSandbox


def test_scaffold_files_completeness_and_validity(tmp_path: Path) -> None:
    sandbox = ProjectSandbox(project_id="test_scaffold_proj", base_dir=tmp_path)
    emitted = emit_frontend_scaffold(sandbox)

    assert set(emitted) == set(SCAFFOLD_FILES)

    # 1. Verify every required file exists on disk
    for rel_path in SCAFFOLD_FILES:
        assert sandbox.file_exists(rel_path), f"Missing scaffold file: {rel_path}"
        content = sandbox.read_file(rel_path)
        assert len(content.strip()) > 0, f"Empty scaffold file: {rel_path}"

    # 2. Verify tsconfig.json is valid JSON with noEmit and JSX configured
    tsconfig = json.loads(sandbox.read_file("frontend/tsconfig.json"))
    assert tsconfig["compilerOptions"]["jsx"] == "react-jsx"
    assert tsconfig["compilerOptions"]["noEmit"] is True
    assert "src" in tsconfig["include"]

    # 3. Verify tsconfig.node.json is valid JSON
    tsconfig_node = json.loads(sandbox.read_file("frontend/tsconfig.node.json"))
    assert "vite.config.ts" in tsconfig_node["include"]

    # 4. Verify package.json contains build script calling tsc
    pkg = json.loads(sandbox.read_file("frontend/package.json"))
    assert "build" in pkg["scripts"]
    assert "tsc" in pkg["scripts"]["build"]
    assert "vite build" in pkg["scripts"]["build"]

    # 5. Verify tailwind and postcss config exist
    tailwind_cfg = sandbox.read_file("frontend/tailwind.config.js")
    assert "tailwindcss" in tailwind_cfg or "content" in tailwind_cfg
    postcss_cfg = sandbox.read_file("frontend/postcss.config.js")
    assert "tailwindcss" in postcss_cfg


def test_scaffold_contains_zero_product_text(tmp_path: Path) -> None:
    """Scaffold files must be strictly configuration/tooling; no hardcoded domain concepts."""
    sandbox = ProjectSandbox(project_id="test_scaffold_clean", base_dir=tmp_path)
    emit_frontend_scaffold(sandbox)

    forbidden_product_terms = [
        "habit",
        "streak",
        "expense",
        "receipt",
        "invoice",
        "monthly totals",
        "sales",
        "crm",
        "court booking",
        "tennis",
        "security event",
    ]

    for rel_path in SCAFFOLD_FILES:
        content = sandbox.read_file(rel_path).lower()
        for term in forbidden_product_terms:
            assert term not in content, f"Scaffold file '{rel_path}' leaked product term '{term}'"
