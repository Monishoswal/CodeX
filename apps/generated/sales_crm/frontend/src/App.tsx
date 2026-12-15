import React, { useEffect, useState } from 'react';
import {
  AdaptiveAppShell,
  AdaptiveLayoutRenderer,
  Button,
  FormField,
  Input,
  Modal,
  Select,
  Toast,
  EntityRecord,
  EntitySpecData,
  PageSpecData,
} from './ui_kit';

const BLUEPRINT = {
  "app_name": "PipelineOps CRM",
  "product_tagline": "Opportunity pipeline stages, revenue forecasting, and deal conversion",
  "domain": {
    "product_kind": "B2B Sales Pipeline & Deal Revenue Tracking",
    "archetype": "crm_pipeline",
    "audience": {
      "who": "Account executives, sales directors, and revenue ops leads",
      "context_of_use": "Daily sales pipeline reviews and revenue forecasting",
      "device_likely_used": "desktop",
      "tech_comfort": "high"
    },
    "core_jobs": [
      "Advance opportunities across qualification and proposal stages",
      "Track deal revenue forecasts and quarterly conversion velocity",
      "Log customer interactions and scheduled executive demos"
    ],
    "primary_object": "sales_deal",
    "tone": "authoritative, revenue-focused, clear",
    "data_shape": "kanban",
    "needs_automation": false,
    "rationale": "Sales teams require a kanban pipeline view to drag deals through stages, paired with funnel conversion analytics and detailed account records."
  },
  "entities": [
    {
      "name": "sales_deal",
      "singular_label": "Sales Deal",
      "plural_label": "Sales Deals",
      "fields": [
        {
          "name": "deal_name",
          "label": "Opportunity Title",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "account_name",
          "label": "Target Account",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "deal_value",
          "label": "Contract Value",
          "field_type": "currency",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "stage",
          "label": "Pipeline Stage",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Prospect",
            "Qualified",
            "Proposal Sent",
            "Contract Review",
            "Closed Won",
            "Closed Lost"
          ],
          "default_value": null
        },
        {
          "name": "contact_email",
          "label": "Executive Contact",
          "field_type": "email",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "close_date",
          "label": "Target Close Date",
          "field_type": "date",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        }
      ],
      "relationships": []
    },
    {
      "name": "deal_activity",
      "singular_label": "Deal Activity",
      "plural_label": "Deal Activities",
      "fields": [
        {
          "name": "activity_type",
          "label": "Interaction Type",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Discovery Call",
            "Product Demo",
            "Proposal Review",
            "Legal Follow-up"
          ],
          "default_value": null
        },
        {
          "name": "summary",
          "label": "Meeting Summary",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "deal_id",
          "label": "Parent Deal",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "is_completed",
          "label": "Completed",
          "field_type": "boolean",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": true
        }
      ],
      "relationships": [
        {
          "target_entity": "sales_deal",
          "kind": "many_to_one",
          "foreign_key": "deal_id"
        }
      ]
    }
  ],
  "pages": [
    {
      "id": "pipeline-kanban",
      "title": "Deal Pipeline Board",
      "route": "/pipeline-kanban",
      "layout": "kanban_board",
      "entities_used": [
        "sales_deal"
      ],
      "primary_actions": [
        "Create Opportunity",
        "Filter by Stage"
      ],
      "empty_state": {
        "headline": "No Active Deals in Pipeline",
        "body": "Create your first enterprise sales opportunity to track stage progression.",
        "cta_label": "New Opportunity",
        "cta_action_id": "create_sales_deal"
      }
    },
    {
      "id": "funnel-analytics",
      "title": "Revenue Funnel & Conversion",
      "route": "/funnel-analytics",
      "layout": "stat_tiles_with_charts",
      "entities_used": [
        "sales_deal"
      ],
      "primary_actions": [
        "Refresh Forecast",
        "Export Summary"
      ],
      "empty_state": {
        "headline": "Insufficient Deal Data for Funnel Analytics",
        "body": "Populate active opportunities to view conversion rates across pipeline stages.",
        "cta_label": "Add First Opportunity",
        "cta_action_id": "create_sales_deal"
      }
    },
    {
      "id": "account-directory",
      "title": "Account & Deal Directory",
      "route": "/account-directory",
      "layout": "master_detail",
      "entities_used": [
        "sales_deal"
      ],
      "primary_actions": [
        "Log Customer Activity",
        "Create Deal"
      ],
      "empty_state": {
        "headline": "Account Directory Is Empty",
        "body": "All committed client relationships and deal notes will appear here.",
        "cta_label": "Add Account Record",
        "cta_action_id": "create_sales_deal"
      }
    }
  ],
  "navigation": {
    "pattern": "sidebar",
    "items": [
      {
        "page_id": "pipeline-kanban",
        "label": "Pipeline Board",
        "icon": "kanban"
      },
      {
        "page_id": "funnel-analytics",
        "label": "Funnel Analytics",
        "icon": "bar-chart-2"
      },
      {
        "page_id": "account-directory",
        "label": "Account Directory",
        "icon": "briefcase"
      }
    ]
  },
  "home_page_id": "pipeline-kanban",
  "automations": [],
  "auth": {
    "required": true,
    "strategy": "token_session",
    "roles": [
      {
        "name": "admin",
        "label": "System Administrator",
        "permissions": [
          "read",
          "write",
          "delete",
          "export",
          "manage_users"
        ],
        "description": "Full administrative control over all PipelineOps CRM data."
      },
      {
        "name": "member",
        "label": "Active Member",
        "permissions": [
          "read",
          "write",
          "export"
        ],
        "description": "Can create and manage personal Sales Deal entries."
      },
      {
        "name": "viewer",
        "label": "Auditor / Read-Only",
        "permissions": [
          "read"
        ],
        "description": "Can view dashboards and reports without modifying data."
      }
    ],
    "protected_entities": [
      "sales_deal"
    ],
    "password_min_length": 10,
    "session_timeout_minutes": 1440,
    "rationale": "Standard session authentication for user workspaces."
  },
  "security": {
    "data_sensitivity": "confidential",
    "rate_limit_rpm": 120,
    "pii_fields": [
      "sales_deal.deal_name",
      "sales_deal.account_name",
      "sales_deal.contact_email"
    ],
    "export_enabled": true,
    "deletion_enabled": true,
    "audit_logging": true,
    "encryption_in_transit": true
  },
  "threat_model": {
    "assets": [
      "PipelineOps CRM SQLite Database",
      "Sales Deal Records",
      "Session Tokens"
    ],
    "trust_boundaries": [
      "Public Internet <-> Reverse Proxy / Vite Frontend",
      "Frontend Client <-> FastAPI Endpoints",
      "Application Layer <-> SQLite Persistence Engine"
    ],
    "threats": [
      {
        "id": "t-auth-bypass",
        "category": "spoofing",
        "asset": "User Authentication & Session Tokens",
        "threat_description": "Adversary attempts brute force or credential stuffing on login endpoint.",
        "attacker_profile": "External malicious actor or automated botnet",
        "attack_path": "Repeated POST requests to authentication endpoint with dictionary passwords.",
        "mitigation": "PBKDF2-HMAC-SHA256 password hashing with salt and in-memory rate limiting.",
        "residual_risk": "low"
      },
      {
        "id": "t-idor-tampering",
        "category": "elevation_of_privilege",
        "asset": "Sales Deal Data Records",
        "threat_description": "User A attempts to modify or delete User B private records by guessing record IDs.",
        "attacker_profile": "Authenticated standard user",
        "attack_path": "Submitting PUT/DELETE requests referencing other tenants record identifiers.",
        "mitigation": "Server-side owner_id verification and RBAC role validation before mutation.",
        "residual_risk": "low"
      },
      {
        "id": "t-data-leakage",
        "category": "information_disclosure",
        "asset": "Account and Exported Data",
        "threat_description": "Unauthorized retrieval of sensitive workspace information.",
        "attacker_profile": "Unauthenticated external network eavesdropper",
        "attack_path": "Interception of API payloads or token theft via XSS.",
        "mitigation": "Strict CORS headers, X-Content-Type-Options, and secure session management.",
        "residual_risk": "low"
      }
    ]
  },
  "analytics": {
    "primary_chart": "funnel",
    "secondary_chart": "bar",
    "kpis": [
      {
        "id": "pipeline_val",
        "label": "Pipeline Value",
        "unit": "$",
        "calculation": "sum(deal_value)",
        "target": null
      },
      {
        "id": "active_deals",
        "label": "Active Opportunities",
        "unit": "deals",
        "calculation": "count(active)",
        "target": null
      },
      {
        "id": "win_rate",
        "label": "Win Rate",
        "unit": "%",
        "calculation": "won / total * 100",
        "target": 35.0
      }
    ],
    "date_filtering": true,
    "export_format": "json"
  },
  "feature_checklist": [
    {
      "id": "feat-core-crud",
      "name": "Sales Deal Lifecycle Management",
      "description": "Create, inspect, update, and remove Sales Deal domain records with persistence.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "User can create a new Sales Deal with required fields.",
        "Database validates input types and persists changes.",
        "Deleted Sales Deal records are safely pruned from the system."
      ],
      "verified_by_test": "test_create_and_query_sales_deal"
    },
    {
      "id": "feat-domain-analytics",
      "name": "Domain KPI & Analytical Visualizations",
      "description": "Real-time visual summaries and KPI computation derived from Sales Deal state.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "Metrics recalculate dynamically from SQLite records.",
        "Chart distributions render without external CDN dependencies."
      ],
      "verified_by_test": "test_analytics_summary_kpi_computation"
    },
    {
      "id": "feat-auth-security",
      "name": "Authentication, Roles & Data Custody",
      "description": "Cryptographic password security, session token management, and per-user privacy.",
      "tier": "recommended",
      "status": "Verified",
      "acceptance_criteria": [
        "Passwords hashed with PBKDF2-HMAC-SHA256 and unique salt.",
        "Data export and account deletion endpoints honor privacy rights."
      ],
      "verified_by_test": "test_authentication_and_data_isolation"
    },
    {
      "id": "feat-data-export-portability",
      "name": "Data Portability & Tabular Export",
      "description": "Export workspace records for offline analysis, archiving, or auditing.",
      "tier": "optional",
      "status": "Verified",
      "acceptance_criteria": [
        "Complete JSON / data export is generated upon request.",
        "User can download their complete record history."
      ],
      "verified_by_test": "test_privacy_data_export"
    }
  ],
  "user_journeys": [
    {
      "id": "uj-onboarding",
      "persona": "Account executives, sales directors, and revenue ops leads",
      "goal": "Initialize workspace and record the first Sales Deal",
      "trigger": "User opens PipelineOps CRM for the first time",
      "steps": [
        {
          "step_number": 1,
          "action": "Navigate to Deal Pipeline Board",
          "expected_result": "Dashboard loads with empty state guidance or sample seed data."
        },
        {
          "step_number": 2,
          "action": "Click '+ Create Opportunity'",
          "expected_result": "Input modal opens with validated form controls."
        },
        {
          "step_number": 3,
          "action": "Fill required values and click Save",
          "expected_result": "Record appears instantly in the layout and updates KPI totals."
        }
      ],
      "outcome": "User has an active, verified Sales Deal in their workspace."
    },
    {
      "id": "uj-review-analytics",
      "persona": "Account executives, sales directors, and revenue ops leads",
      "goal": "Review performance trends, filter by date, and audit status",
      "trigger": "Periodic review routine or operational check-in",
      "steps": [
        {
          "step_number": 1,
          "action": "View Deal Pipeline Board charts and KPI cards",
          "expected_result": "Visual charts display real distributions calculated from active records."
        },
        {
          "step_number": 2,
          "action": "Apply status filter or search keyword",
          "expected_result": "Table and metrics narrow immediately to matching entries."
        }
      ],
      "outcome": "User gains actionable domain insight from their data."
    }
  ],
  "business_rules": [
    "Every Sales Deal must have a unique identifier and required core attributes.",
    "Numeric metrics (amounts, streaks, scores) must not be negative.",
    "Users may only update or delete records they own unless granted administrative role.",
    "Exported data sets must reflect currently committed database state accurately."
  ]
} as const;
const DESIGN_DIRECTION = {
  "direction_id": "kanban_focus",
  "palette": {
    "primary": "#047857",
    "primary_foreground": "#FFFFFF",
    "accent": "#0369A1",
    "neutral_ramp": [
      "#F3F4F6",
      "#E5E7EB",
      "#D1D5DB",
      "#9CA3AF",
      "#6B7280",
      "#4B5563",
      "#374151",
      "#1F2937",
      "#111827"
    ],
    "surface": "#F3F4F6",
    "surface_elevated": "#FFFFFF",
    "border": "#5B6472",
    "text": "#111827",
    "text_muted": "#374151",
    "focus_ring": "#047857",
    "success": "#157347",
    "warning": "#854D0E",
    "danger": "#B91C1C"
  },
  "color_mode": "light",
  "typography": {
    "heading_font": "DM Sans",
    "body_font": "Inter",
    "mono_font": "JetBrains Mono",
    "scale_ratio": 1.2
  },
  "shape": {
    "radius_class": "round",
    "border_style": "hairline",
    "shadow_style": "flat"
  },
  "density": "compact",
  "motion": "subtle",
  "iconography": "outline",
  "brand_mark": {
    "kind": "geometric_glyph",
    "glyph_primitive": "hex_grid",
    "monogram_letters": "PO"
  },
  "copy_voice": "Direct, status-first workflow microcopy (Backlog, In Progress, Shipped).",
  "rationale": "Executive enterprise CRM aesthetic with deep emerald pipeline accents, high information density, and clear contrast for high-stakes deal tracking."
} as const;
const SAMPLE_SEED_DATA: Record<string, EntityRecord[]> = {
  "sales_deal": [
    {
      "id": "deal-101",
      "deal_name": "Acme Cloud Infrastructure Migration",
      "account_name": "Acme Industrial Holdings",
      "deal_value": 85000.0,
      "stage": "Proposal Sent",
      "contact_email": "r.chen@acme-holdings.example",
      "close_date": "2026-11-15"
    },
    {
      "id": "deal-102",
      "deal_name": "Globex Security Audit & SOC Platform",
      "account_name": "Globex Systems International",
      "deal_value": 42000.0,
      "stage": "Qualified",
      "contact_email": "s.miller@globex.example",
      "close_date": "2026-11-30"
    },
    {
      "id": "deal-103",
      "deal_name": "Stark Enterprise Telemetry Suite",
      "account_name": "Stark Logistics Group",
      "deal_value": 120000.0,
      "stage": "Contract Review",
      "contact_email": "p.potts@starklogistics.example",
      "close_date": "2026-10-31"
    },
    {
      "id": "deal-104",
      "deal_name": "Initech Automated Billing Integration",
      "account_name": "Initech Software Corp",
      "deal_value": 28000.0,
      "stage": "Prospect",
      "contact_email": "b.gibbons@initech.example",
      "close_date": "2026-12-10"
    }
  ],
  "deal_activity": [
    {
      "id": "act-1",
      "activity_type": "Product Demo",
      "summary": "Demonstrated multi-tenant pipeline controls to VP of Engineering.",
      "deal_id": "deal-101",
      "is_completed": true
    },
    {
      "id": "act-2",
      "activity_type": "Legal Follow-up",
      "summary": "Shared data security compliance pack and redlined SLA terms.",
      "deal_id": "deal-103",
      "is_completed": false
    }
  ]
};
const BRAND_SVG_MARKUP = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" focusable=\"false\"><polygon points=\"12,3 19,7 19,15 12,19 5,15 5,7\" stroke=\"currentColor\" stroke-width=\"2\" fill=\"none\"/><circle cx=\"12\" cy=\"11\" r=\"2.5\" fill=\"currentColor\"/></svg>";
const NUMERIC_TYPES = new Set(['integer', 'float', 'currency']);

export default function App(): React.ReactElement {
  const [activePageId, setActivePageId] = useState<string>(BLUEPRINT.home_page_id);
  const [recordsByEntity, setRecordsByEntity] = useState<Record<string, EntityRecord[]>>(() => {
    if (SAMPLE_SEED_DATA && Object.keys(SAMPLE_SEED_DATA).length > 0) {
      return JSON.parse(JSON.stringify(SAMPLE_SEED_DATA));
    }
    const initial: Record<string, EntityRecord[]> = {};
    for (const ent of BLUEPRINT.entities) {
      initial[ent.name] = [];
    }
    return initial;
  });
  const [isModalOpen, setIsModalOpen] = useState<boolean>(false);
  const [formState, setFormState] = useState<Record<string, string | number | boolean>>({});
  const [toastMsg, setToastMsg] = useState<string | null>(null);

  const pages = BLUEPRINT.pages as unknown as PageSpecData[];
  const entities = BLUEPRINT.entities as unknown as EntitySpecData[];
  const activePage = pages.find((p) => p.id === activePageId) || pages[0];
  const primaryEntityName = activePage.entities_used[0] || entities[0].name;
  const activeEntity = entities.find((e) => e.name === primaryEntityName) || entities[0];
  const activeRecords = recordsByEntity[activeEntity.name] || [];

  useEffect(() => {
    for (const ent of entities) {
      fetch(`/api/${ent.name}`)
        .then((r) => (r.ok ? r.json() : null))
        .then((data: EntityRecord[] | null) => {
          if (Array.isArray(data) && data.length > 0) {
            setRecordsByEntity((prev) => ({ ...prev, [ent.name]: data }));
          }
        })
        .catch(() => {
          // Offline mode uses in-memory state
        });
    }

    const canvas = document.getElementById('motion-canvas') as HTMLCanvasElement | null;
    let animId: number | null = null;
    if (canvas) {
      const ctx = canvas.getContext('2d');
      if (ctx) {
        let width = window.innerWidth;
        let height = window.innerHeight;
        let dpr = window.devicePixelRatio || 1;
        const resize = () => {
          width = window.innerWidth;
          height = window.innerHeight;
          dpr = window.devicePixelRatio || 1;
          canvas.width = Math.round(width * dpr);
          canvas.height = Math.round(height * dpr);
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        };
        window.addEventListener('resize', resize);
        resize();

        const prim = DESIGN_DIRECTION.palette.primary || '#6366F1';
        const particles = Array.from({ length: 32 }, () => ({
          x: Math.random() * width,
          y: Math.random() * height,
          vx: (Math.random() - 0.5) * 0.7,
          vy: (Math.random() - 0.5) * 0.7,
          radius: Math.random() * 2.2 + 1,
        }));

        const loop = () => {
          if (!document.hidden) {
            ctx.clearRect(0, 0, width, height);
            ctx.fillStyle = prim;
            ctx.globalAlpha = 0.35;
            for (const p of particles) {
              p.x = (p.x + p.vx + width) % width;
              p.y = (p.y + p.vy + height) % height;
              ctx.beginPath();
              ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
              ctx.fill();
            }
            ctx.globalAlpha = 1.0;
          }
          animId = requestAnimationFrame(loop);
        };
        animId = requestAnimationFrame(loop);
        return () => {
          window.removeEventListener('resize', resize);
          if (animId) cancelAnimationFrame(animId);
        };
      }
    }
  }, []);

  const openCreateModal = (): void => {
    const defaults: Record<string, string | number | boolean> = {};
    for (const fld of activeEntity.fields) {
      if (fld.field_type === 'boolean') {
        defaults[fld.name] = Boolean(fld.default_value ?? false);
      } else if (NUMERIC_TYPES.has(fld.field_type)) {
        defaults[fld.name] = Number(fld.default_value ?? 0);
      } else if (fld.field_type === 'enum' && fld.enum_values && fld.enum_values.length > 0) {
        defaults[fld.name] = fld.enum_values[0];
      } else {
        defaults[fld.name] = String(fld.default_value ?? '');
      }
    }
    setFormState(defaults);
    setIsModalOpen(true);
  };

  const handleCreateRecord = (): void => {
    const newRecord: EntityRecord = {
      id: `${activeEntity.name}-${Date.now()}`,
      ...formState,
    };
    setRecordsByEntity((prev) => ({
      ...prev,
      [activeEntity.name]: [newRecord, ...(prev[activeEntity.name] || [])],
    }));
    fetch(`/api/${activeEntity.name}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(formState),
    }).catch(() => undefined);
    setIsModalOpen(false);
    setToastMsg(`Saved ${activeEntity.singular_label}`);
  };

  const handleLoadSampleSeedData = (): void => {
    setRecordsByEntity(SAMPLE_SEED_DATA);
    fetch('/api/seed', { method: 'POST' }).catch(() => undefined);
    setToastMsg('Loaded domain sample records');
  };

  const handleDeleteRecord = (recordId: string): void => {
    setRecordsByEntity((prev) => ({
      ...prev,
      [activeEntity.name]: (prev[activeEntity.name] || []).filter((r) => String(r.id) !== recordId),
    }));
    fetch(`/api/${activeEntity.name}/${recordId}`, {
      method: 'DELETE',
    }).catch(() => undefined);
    setToastMsg(`Removed ${activeEntity.singular_label}`);
  };

  const [isLiveTouched, setIsLiveTouched] = useState<boolean>(false);

  const handleExportJsonData = (): void => {
    const jsonStr = JSON.stringify(recordsByEntity, null, 2);
    const blob = new Blob([jsonStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${BLUEPRINT.app_name.toLowerCase().replace(/[^a-z0-9]/g, '_')}_export.json`;
    a.click();
    URL.revokeObjectURL(url);
    setToastMsg('Workspace records exported');
  };

  const handleToggleBoolean = (recordId: string, fieldName: string): void => {
    setIsLiveTouched(true);
    setRecordsByEntity((prev) => ({
      ...prev,
      [activeEntity.name]: (prev[activeEntity.name] || []).map((r) =>
        String(r.id) === recordId ? { ...r, [fieldName]: !r[fieldName] } : r
      ),
    }));
  };

  return (
    <div className="min-h-screen bg-surface text-text font-body">
      <AdaptiveAppShell
        pattern={BLUEPRINT.navigation.pattern}
        appName={BLUEPRINT.app_name}
        tagline={BLUEPRINT.product_tagline}
        brandMark={
          <span
            className="inline-flex items-center"
            dangerouslySetInnerHTML={{ __html: BRAND_SVG_MARKUP }}
          />
        }
        navItems={BLUEPRINT.navigation.items.map((item) => ({
          page_id: item.page_id,
          label: item.label,
          icon: item.icon,
        }))}
        activePageId={activePage.id}
        onSelectPage={setActivePageId}
        primaryAction={
          <div className="flex items-center gap-2">
            {isLiveTouched ? (
              <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold bg-emerald-500/15 text-emerald-700 border border-emerald-500/30">
                Live Data
              </span>
            ) : activeRecords.length > 0 ? (
              <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold bg-amber-500/15 text-amber-700 border border-amber-500/30">
                Demo Seed Data
              </span>
            ) : null}
            {activeRecords.length === 0 && (
              <Button variant="secondary" onClick={handleLoadSampleSeedData}>
                Load Sample Data
              </Button>
            )}
            {activeRecords.length > 0 && (
              <Button variant="secondary" onClick={handleExportJsonData}>
                Export Data
              </Button>
            )}
            <Button variant="primary" onClick={openCreateModal}>
              + {activePage.primary_actions[0] || `New ${activeEntity.singular_label}`}
            </Button>
          </div>
        }
      >
        <div className="space-y-4">
          {toastMsg && (
            <div className="flex justify-between items-center">
              <Toast message={toastMsg} tone="success" />
              <Button variant="ghost" onClick={() => setToastMsg(null)}>Dismiss</Button>
            </div>
          )}
          <AdaptiveLayoutRenderer
            page={activePage}
            entity={activeEntity}
            records={activeRecords}
            onOpenCreate={openCreateModal}
            onDeleteRecord={handleDeleteRecord}
            onToggleBoolean={handleToggleBoolean}
          />
        </div>
      </AdaptiveAppShell>

      <Modal
        open={isModalOpen}
        title={`Add ${activeEntity.singular_label}`}
        onClose={() => setIsModalOpen(false)}
      >
        <div className="space-y-3">
          {activeEntity.fields.map((fld) => (
            <FormField key={fld.name} label={fld.label} required={fld.required}>
              {fld.field_type === 'enum' && fld.enum_values ? (
                <Select
                  value={String(formState[fld.name] ?? fld.enum_values[0] ?? '')}
                  options={fld.enum_values.map((v) => ({ value: v, label: v }))}
                  onChange={(val) => setFormState((prev) => ({ ...prev, [fld.name]: val }))}
                />
              ) : (
                <Input
                  type={
                    NUMERIC_TYPES.has(fld.field_type)
                      ? 'number'
                      : fld.field_type === 'date'
                        ? 'date'
                        : 'text'
                  }
                  value={String(formState[fld.name] ?? '')}
                  placeholder={`Enter ${fld.label}`}
                  onChange={(val) =>
                    setFormState((prev) => ({
                      ...prev,
                      [fld.name]: NUMERIC_TYPES.has(fld.field_type) ? Number(val) : val,
                    }))
                  }
                />
              )}
            </FormField>
          ))}
          <div className="flex justify-end gap-2 pt-3">
            <Button variant="secondary" onClick={() => setIsModalOpen(false)}>
              Cancel
            </Button>
            <Button variant="primary" onClick={handleCreateRecord}>
              Save {activeEntity.singular_label}
            </Button>
          </div>
        </div>
      </Modal>
      
    </div>
  );
}
