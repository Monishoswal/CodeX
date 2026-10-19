"""
Unit tests for Ghostwriter's feature catalog integrity and dependency cascade engine.
"""

from engine.features.catalog import (
    FEATURE_CATALOG,
    get_catalog_map,
    resolve_dependencies,
    validate_catalog,
)
from engine.features.schemas import FeatureDefaultState, FeatureStatus


def test_catalog_validation_clean():
    """Verify catalog has zero duplicate IDs, valid foreign keys, and length compliance."""
    errors = validate_catalog()
    assert errors == [], f"Catalog validation errors found: {errors}"


def test_catalog_minimum_count():
    """Verify catalog meets the >= 60 items requirement."""
    assert len(FEATURE_CATALOG) >= 60, f"Expected >= 60 features, got {len(FEATURE_CATALOG)}"


def test_catalog_copy_constraints():
    """Verify all feature names <= 30 chars and summaries <= 60 chars."""
    for item in FEATURE_CATALOG:
        assert len(item.name) <= 30, f"{item.id} name '{item.name}' exceeds 30 chars"
        assert len(item.summary) <= 60, f"{item.id} summary '{item.summary}' exceeds 60 chars"
        assert item.name == item.name.strip()
        assert item.summary == item.summary.strip()


def test_catalog_core_features_locked():
    """Verify core features like CRUD and required fields are locked ON."""
    catalog_map = get_catalog_map()
    crud = catalog_map.get("data.records_crud")
    assert crud is not None
    assert crud.default_state == FeatureDefaultState.LOCKED
    assert crud.status == FeatureStatus.AVAILABLE


def test_dependency_cascade_enable():
    """Enabling roles & permissions must automatically enable user accounts."""
    current_enabled = set()
    next_enabled, auto_enabled, auto_disabled = resolve_dependencies(
        current_enabled=current_enabled,
        requested_id="accounts.roles",
        enable=True,
    )
    assert "accounts.roles" in next_enabled
    assert "accounts.users" in next_enabled
    assert "accounts.users" in auto_enabled
    assert auto_disabled == []


def test_dependency_cascade_disable():
    """Disabling user accounts must automatically cascade-disable roles and audit log."""
    current_enabled = {"accounts.users", "accounts.roles", "admin.audit_log", "find.search"}
    next_enabled, auto_enabled, auto_disabled = resolve_dependencies(
        current_enabled=current_enabled,
        requested_id="accounts.users",
        enable=False,
    )
    assert "accounts.users" not in next_enabled
    assert "accounts.roles" not in next_enabled
    assert "admin.audit_log" not in next_enabled
    assert "find.search" in next_enabled  # independent feature remains on
    assert set(auto_disabled) == {"accounts.roles", "admin.audit_log"}
    assert auto_enabled == []
