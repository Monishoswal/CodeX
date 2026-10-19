"""
Source of truth feature catalog for Ghostwriter.
Contains 65 curated features across 12 product categories.
"""

from typing import List, Optional
from engine.features.schemas import (
    FeatureDefaultState,
    FeatureItem,
    FeatureSource,
    FeatureStatus,
)

CATALOG_VERSION = "1.0.0"

FEATURE_CATALOG: List[FeatureItem] = [
    # ----------------------------------------------------
    # 1. Accounts & access
    # ----------------------------------------------------
    FeatureItem(
        id="accounts.users",
        name="User accounts",
        summary="Sign in with email and password",
        category="Accounts & access",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.accounts.users",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="accounts.google_auth",
        name="Sign in with Google",
        summary="One-click social login via Google OAuth",
        category="Accounts & access",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        requires=["accounts.users"],
        capability="capability.accounts.google_auth",
        setup_note="Requires Google Client ID in settings.",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="accounts.roles",
        name="Roles & permissions",
        summary="Control who can view, edit, or delete records",
        category="Accounts & access",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        requires=["accounts.users"],
        capability="capability.accounts.roles",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="accounts.team_invites",
        name="Team invites",
        summary="Invite coworkers to join via email",
        category="Accounts & access",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        requires=["accounts.users"],
        capability="capability.accounts.team_invites",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="accounts.password_reset",
        name="Password reset",
        summary="Self-serve password recovery via email link",
        category="Accounts & access",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        requires=["accounts.users"],
        capability="capability.accounts.password_reset",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="accounts.2fa",
        name="Two-step verification",
        summary="Extra security via authenticator app codes",
        category="Accounts & access",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        requires=["accounts.users"],
        capability="capability.accounts.2fa",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 2. Data management
    # ----------------------------------------------------
    FeatureItem(
        id="data.records_crud",
        name="Add & edit records",
        summary="Create, view, update, and remove data records",
        category="Data management",
        default_state=FeatureDefaultState.LOCKED,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.records_crud",
        source=FeatureSource.CORE,
    ),
    FeatureItem(
        id="data.required_fields",
        name="Required fields",
        summary="Ensure critical columns are never left blank",
        category="Data management",
        default_state=FeatureDefaultState.LOCKED,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.required_fields",
        source=FeatureSource.CORE,
    ),
    FeatureItem(
        id="data.field_validation",
        name="Field validation",
        summary="Verify dates, emails, and numeric ranges",
        category="Data management",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.field_validation",
        source=FeatureSource.CORE,
    ),
    FeatureItem(
        id="data.duplicate_guard",
        name="Duplicate detection",
        summary="Flag and prevent accidental duplicate submissions",
        category="Data management",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.duplicate_guard",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="data.bulk_edit",
        name="Bulk edit",
        summary="Update or delete multiple rows at once",
        category="Data management",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.bulk_edit",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="data.soft_delete",
        name="Soft delete & restore",
        summary="Recover deleted records from a recycle bin",
        category="Data management",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.soft_delete",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="data.change_history",
        name="Change history",
        summary="Inspect past revisions and who modified rows",
        category="Data management",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.data.change_history",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 3. Find & organize
    # ----------------------------------------------------
    FeatureItem(
        id="find.search",
        name="Search",
        summary="Find records fast by any text or numeric field",
        category="Find & organize",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.find.search",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="find.filters",
        name="Filters",
        summary="Filter data by status, date range, or category",
        category="Find & organize",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.find.filters",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="find.sort",
        name="Multi-column sort",
        summary="Sort tables by clicking any column header",
        category="Find & organize",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.find.sort",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="find.saved_views",
        name="Saved views",
        summary="Save custom filter and sort configurations",
        category="Find & organize",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        requires=["find.filters"],
        capability="capability.find.saved_views",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="find.tags",
        name="Tags & labels",
        summary="Organize records with color-coded custom tags",
        category="Find & organize",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.find.tags",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="find.categories",
        name="Categories",
        summary="Group related records into structured categories",
        category="Find & organize",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.find.categories",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="find.favorites",
        name="Favorites",
        summary="Bookmark important records for quick access",
        category="Find & organize",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.find.favorites",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 4. Views
    # ----------------------------------------------------
    FeatureItem(
        id="view.table",
        name="Table view",
        summary="Standard spreadsheet-like tabular data view",
        category="Views",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.view.table",
        source=FeatureSource.CORE,
    ),
    FeatureItem(
        id="view.cards",
        name="Card view",
        summary="Display records as visual media cards",
        category="Views",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.view.cards",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="view.calendar",
        name="Calendar view",
        summary="View date-based records on a calendar grid",
        category="Views",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.view.calendar",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="view.kanban_board",
        name="Board view",
        summary="Drag-and-drop status lanes for progress tracking",
        category="Views",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.view.kanban_board",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="view.timeline",
        name="Timeline",
        summary="Chronological horizontal timeline view of records",
        category="Views",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.view.timeline",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="view.map_list",
        name="Map list",
        summary="Pin records with addresses or coordinates on a map",
        category="Views",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.view.map_list",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 5. Reports & charts
    # ----------------------------------------------------
    FeatureItem(
        id="report.dashboard",
        name="Dashboard",
        summary="Executive overview with key metrics and counters",
        category="Reports & charts",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.report.dashboard",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="report.trend_charts",
        name="Trend charts",
        summary="Interactive line and bar charts tracking metrics",
        category="Reports & charts",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        requires=["report.dashboard"],
        capability="capability.report.trend_charts",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="report.monthly_summary",
        name="Monthly summary",
        summary="Aggregated breakdown of totals by calendar month",
        category="Reports & charts",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.report.monthly_summary",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="report.printable",
        name="Printable reports",
        summary="Printer-ready executive summaries with clean layouts",
        category="Reports & charts",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.report.printable",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="report.kpi_goals",
        name="Goal tracking",
        summary="Set targets and track percentage progress towards goals",
        category="Reports & charts",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.report.kpi_goals",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 6. Import & export
    # ----------------------------------------------------
    FeatureItem(
        id="io.import_csv",
        name="Import from CSV",
        summary="Upload CSV or Excel spreadsheets to seed records",
        category="Import & export",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.io.import_csv",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="io.import_legacy",
        name="Import from old system",
        summary="Map and migrate exported data from existing software",
        category="Import & export",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        requires=["io.import_csv"],
        capability="capability.io.import_legacy",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="io.export_csv",
        name="Export to CSV",
        summary="Download filtered datasets as spreadsheet files",
        category="Import & export",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.io.export_csv",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="io.export_pdf",
        name="Export to PDF",
        summary="Download formatted reports and records as PDF",
        category="Import & export",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.io.export_pdf",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="io.scheduled_export",
        name="Scheduled exports",
        summary="Email automated weekly or monthly data snapshots",
        category="Import & export",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        requires=["io.export_csv"],
        capability="capability.io.scheduled_export",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 7. Notifications
    # ----------------------------------------------------
    FeatureItem(
        id="notify.in_app",
        name="In-app notifications",
        summary="Bell icon alert feed for important system events",
        category="Notifications",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.notify.in_app",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="notify.email_alerts",
        name="Email alerts",
        summary="Deliver immediate email notifications on key events",
        category="Notifications",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        capability="capability.notify.email_alerts",
        setup_note="Requires SMTP or email provider configuration.",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="notify.reminders",
        name="Reminders",
        summary="Schedule reminder alerts before upcoming due dates",
        category="Notifications",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.notify.reminders",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="notify.digest",
        name="Digest emails",
        summary="Consolidate daily or weekly activity into one email",
        category="Notifications",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        requires=["notify.email_alerts"],
        capability="capability.notify.digest",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 8. Collaboration
    # ----------------------------------------------------
    FeatureItem(
        id="collab.comments",
        name="Comments",
        summary="Discuss records with inline conversation threads",
        category="Collaboration",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        requires=["accounts.users"],
        capability="capability.collab.comments",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="collab.assignments",
        name="Assign to someone",
        summary="Assign records or tasks to specific team members",
        category="Collaboration",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        requires=["accounts.users"],
        capability="capability.collab.assignments",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="collab.activity_feed",
        name="Activity feed",
        summary="Chronological log of team updates and changes",
        category="Collaboration",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.collab.activity_feed",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="collab.shared_links",
        name="Shared links",
        summary="Generate read-only secret links to share with guests",
        category="Collaboration",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.collab.shared_links",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="collab.attachments",
        name="File attachments",
        summary="Attach documents, receipts, and images to records",
        category="Collaboration",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.collab.attachments",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 9. Automation
    # ----------------------------------------------------
    FeatureItem(
        id="auto.triggers",
        name="Rules & triggers",
        summary="Run custom automated actions when conditions are met",
        category="Automation",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.auto.triggers",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="auto.schedules",
        name="Scheduled runs",
        summary="Execute periodic workflows on daily or weekly timers",
        category="Automation",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.auto.schedules",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="auto.webhooks",
        name="Webhooks",
        summary="Notify external web endpoints when records update",
        category="Automation",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        capability="capability.auto.webhooks",
        setup_note="Requires target webhook URL and optional signing secret.",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="auto.cleansing",
        name="Auto-clean data",
        summary="Trim whitespace and standardize dates on entry",
        category="Automation",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.auto.cleansing",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="auto.replay",
        name="Run history & replay",
        summary="Review past automated runs and replay failed batches",
        category="Automation",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.auto.replay",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 10. Integrations
    # ----------------------------------------------------
    FeatureItem(
        id="integ.calendar_sync",
        name="Calendar sync",
        summary="Sync scheduled items directly to Google or Apple Calendar",
        category="Integrations",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.integ.calendar_sync",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="integ.stripe_payments",
        name="Payment processing",
        summary="Accept credit cards and manage customer checkouts",
        category="Integrations",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        capability="capability.integ.stripe_payments",
        setup_note="Requires Stripe Publishable & Secret API keys.",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="integ.email_smtp",
        name="Email provider",
        summary="Connect custom domain SMTP or Resend service",
        category="Integrations",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        capability="capability.integ.email_smtp",
        setup_note="Requires SMTP host credentials or API key.",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="integ.s3_storage",
        name="Cloud storage",
        summary="Store large attachments in private S3 or GCS buckets",
        category="Integrations",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        capability="capability.integ.s3_storage",
        setup_note="Requires bucket name and cloud access keys.",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="integ.slack_alerts",
        name="Slack alerts",
        summary="Broadcast activity updates directly to Slack channels",
        category="Integrations",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.NEEDS_SETUP,
        capability="capability.integ.slack_alerts",
        setup_note="Requires Slack Incoming Webhook URL.",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 11. Design & comfort
    # ----------------------------------------------------
    FeatureItem(
        id="design.dark_mode",
        name="Dark mode",
        summary="Toggle between light and dark visual color schemes",
        category="Design & comfort",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.design.dark_mode",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="design.screenshot_match",
        name="Match my design",
        summary="Replicate layout and styling from uploaded screenshot",
        category="Design & comfort",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.design.screenshot_match",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="design.custom_branding",
        name="Custom colors & logo",
        summary="Upload brand logo and customize primary accent colors",
        category="Design & comfort",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.AVAILABLE,
        capability="capability.design.custom_branding",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="design.responsive_mobile",
        name="Mobile-friendly layout",
        summary="Responsive navigation drawer and touch targets",
        category="Design & comfort",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.design.responsive_mobile",
        source=FeatureSource.CORE,
    ),
    FeatureItem(
        id="design.i18n",
        name="Multiple languages",
        summary="Translate interface text across English and other locales",
        category="Design & comfort",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.design.i18n",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="design.a11y_mode",
        name="Accessibility mode",
        summary="High contrast and enhanced keyboard navigation focus",
        category="Design & comfort",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        capability="capability.design.a11y_mode",
        source=FeatureSource.CATALOG,
    ),

    # ----------------------------------------------------
    # 12. Safety & admin
    # ----------------------------------------------------
    FeatureItem(
        id="admin.audit_log",
        name="Audit log",
        summary="Immutable log of all user logins and system changes",
        category="Safety & admin",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        requires=["accounts.users"],
        capability="capability.admin.audit_log",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="admin.backups",
        name="Automated backups",
        summary="Daily database snapshot archives for disaster recovery",
        category="Safety & admin",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.admin.backups",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="admin.control_panel",
        name="Admin panel",
        summary="Manage registered users, settings, and health metrics",
        category="Safety & admin",
        default_state=FeatureDefaultState.ON,
        status=FeatureStatus.AVAILABLE,
        requires=["accounts.users", "accounts.roles"],
        capability="capability.admin.control_panel",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="admin.quotas",
        name="Usage limits",
        summary="Enforce rate limits and upload volume caps",
        category="Safety & admin",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.admin.quotas",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="admin.privacy_controls",
        name="Privacy controls",
        summary="GDPR data export and account erasure tools",
        category="Safety & admin",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.admin.privacy_controls",
        source=FeatureSource.CATALOG,
    ),
    FeatureItem(
        id="admin.retention_rules",
        name="Data retention",
        summary="Automatically purge expired records after 90 days",
        category="Safety & admin",
        default_state=FeatureDefaultState.OFF,
        status=FeatureStatus.PLANNED,
        capability="capability.admin.retention_rules",
        source=FeatureSource.CATALOG,
    ),
]


def get_catalog_map() -> dict[str, FeatureItem]:
    """Returns a lookup dictionary mapping feature ID to FeatureItem."""
    return {item.id: item for item in FEATURE_CATALOG}


def validate_catalog() -> List[str]:
    """
    Validates catalog integrity:
    - Unique IDs
    - All requirements and conflicts reference real IDs
    - No self-dependencies
    - Name length <= 30
    - Summary length <= 60
    """
    errors: List[str] = []
    seen_ids = set()
    catalog_map = get_catalog_map()

    for item in FEATURE_CATALOG:
        if item.id in seen_ids:
            errors.append(f"Duplicate feature ID: {item.id}")
        seen_ids.add(item.id)

        if len(item.name) > 30:
            errors.append(f"Name exceeds 30 chars: '{item.name}' ({len(item.name)})")

        if len(item.summary) > 60:
            errors.append(f"Summary exceeds 60 chars: '{item.summary}' ({len(item.summary)})")

        for req in item.requires:
            if req == item.id:
                errors.append(f"Feature cannot require itself: {item.id}")
            elif req not in catalog_map:
                errors.append(f"Feature {item.id} requires non-existent feature: {req}")

        for conf in item.conflicts:
            if conf == item.id:
                errors.append(f"Feature cannot conflict with itself: {item.id}")
            elif conf not in catalog_map:
                errors.append(f"Feature {item.id} conflicts with non-existent feature: {conf}")

    return errors


def resolve_dependencies(
    current_enabled: set[str],
    requested_id: str,
    enable: bool,
) -> tuple[set[str], list[str], list[str]]:
    """
    Deterministically computes dependency cascades:
    - Enabling an item automatically enables all its required features.
    - Disabling an item automatically disables any features that depend on it.
    Returns: (next_enabled, auto_enabled, auto_disabled)
    """
    catalog_map = get_catalog_map()
    next_enabled = set(current_enabled)
    auto_enabled: list[str] = []
    auto_disabled: list[str] = []

    if enable:
        next_enabled.add(requested_id)
        # Recursively enable requirements
        to_check = [requested_id]
        while to_check:
            curr = to_check.pop(0)
            item = catalog_map.get(curr)
            if not item:
                continue
            for req in item.requires:
                if req not in next_enabled:
                    next_enabled.add(req)
                    auto_enabled.append(req)
                    to_check.append(req)
    else:
        next_enabled.discard(requested_id)
        # Recursively disable dependents
        changed = True
        while changed:
            changed = False
            for active_id in list(next_enabled):
                item = catalog_map.get(active_id)
                if not item:
                    continue
                # If any requirement of an active item is missing, disable it
                if any(req not in next_enabled for req in item.requires):
                    next_enabled.discard(active_id)
                    auto_disabled.append(active_id)
                    changed = True

    return next_enabled, auto_enabled, auto_disabled
