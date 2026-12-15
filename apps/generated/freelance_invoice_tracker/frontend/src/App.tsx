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
  "app_name": "FolioNote Billing",
  "product_tagline": "Formal client invoice statements, retainer milestones, and aging receivables",
  "domain": {
    "product_kind": "Independent Consultant & Freelance Client Invoice Ledger",
    "archetype": "finance_ledger",
    "audience": {
      "who": "Independent designers, software consultants, and boutique studio principals",
      "context_of_use": "Desktop billing review and client statement dispatch",
      "device_likely_used": "desktop",
      "tech_comfort": "high"
    },
    "core_jobs": [
      "Draft and inspect itemized client invoice documents ready for dispatch",
      "Track overdue retainers, paid milestones, and tax withholding in the ledger",
      "Log billable project retainers and client payment terms"
    ],
    "primary_object": "client_invoice",
    "tone": "authoritative",
    "data_shape": "document",
    "needs_automation": false,
    "rationale": "Freelancers issuing formal client statements need a document-first invoice composer and crisp aging ledger rather than a generic chart dashboard."
  },
  "entities": [
    {
      "name": "client_invoice",
      "singular_label": "Client Invoice",
      "plural_label": "Client Invoices",
      "fields": [
        {
          "name": "invoice_number",
          "label": "Invoice Number",
          "field_type": "string",
          "required": true,
          "unique": true,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "client_organization",
          "label": "Client Organization",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "engagement_scope",
          "label": "Milestone / Deliverable Scope",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "due_date",
          "label": "Payment Due Date",
          "field_type": "date",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "invoice_amount",
          "label": "Invoice Total",
          "field_type": "currency",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "payment_state",
          "label": "Settlement Status",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Paid in Full",
            "Sent - Net 15",
            "Overdue Follow-Up",
            "Draft"
          ],
          "default_value": null
        }
      ],
      "relationships": []
    },
    {
      "name": "client_retainer",
      "singular_label": "Client Retainer",
      "plural_label": "Client Retainers",
      "fields": [
        {
          "name": "client_name",
          "label": "Client Account",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "billing_cadence",
          "label": "Billing Cadence",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Monthly Retainer",
            "Fixed Milestone",
            "Hourly Advisory"
          ],
          "default_value": null
        },
        {
          "name": "monthly_cap",
          "label": "Contract Value",
          "field_type": "currency",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        }
      ],
      "relationships": []
    }
  ],
  "pages": [
    {
      "id": "invoice-statements",
      "title": "Client Invoice Statements",
      "route": "/invoice-statements",
      "layout": "report_document",
      "entities_used": [
        "client_invoice"
      ],
      "primary_actions": [
        "Issue New Invoice",
        "Mark Paid in Full"
      ],
      "empty_state": {
        "headline": "No Client Invoices Issued Yet",
        "body": "Draft your first formal milestone or retainer invoice with Net-15 payment terms and itemized scope.",
        "cta_label": "Draft First Client Invoice",
        "cta_action_id": "create_client_invoice"
      }
    },
    {
      "id": "receivables-ledger",
      "title": "Receivables Aging Ledger",
      "route": "/receivables-ledger",
      "layout": "data_table_with_filters",
      "entities_used": [
        "client_invoice"
      ],
      "primary_actions": [
        "Filter Overdue",
        "Issue New Invoice"
      ],
      "empty_state": {
        "headline": "Receivables Ledger Is Clear",
        "body": "Issued invoices and settlement dates will be tracked in this table.",
        "cta_label": "Add Invoice Entry",
        "cta_action_id": "create_client_invoice"
      }
    },
    {
      "id": "active-retainers",
      "title": "Client Retainer Agreements",
      "route": "/active-retainers",
      "layout": "single_form",
      "entities_used": [
        "client_retainer"
      ],
      "primary_actions": [
        "Register Retainer Agreement"
      ],
      "empty_state": {
        "headline": "No Active Retainer Contracts",
        "body": "Record a recurring client retainer or fixed-fee advisory agreement.",
        "cta_label": "Add Client Retainer",
        "cta_action_id": "create_client_retainer"
      }
    }
  ],
  "navigation": {
    "pattern": "split_master_detail",
    "items": [
      {
        "page_id": "invoice-statements",
        "label": "Invoice Statements",
        "icon": "file-text"
      },
      {
        "page_id": "receivables-ledger",
        "label": "Aging Ledger",
        "icon": "dollar-sign"
      },
      {
        "page_id": "active-retainers",
        "label": "Retainers",
        "icon": "briefcase"
      }
    ]
  },
  "home_page_id": "invoice-statements",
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
        "description": "Full administrative control over all FolioNote Billing data."
      },
      {
        "name": "member",
        "label": "Active Member",
        "permissions": [
          "read",
          "write",
          "export"
        ],
        "description": "Can create and manage personal Client Invoice entries."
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
      "client_invoice"
    ],
    "password_min_length": 10,
    "session_timeout_minutes": 1440,
    "rationale": "Standard session authentication for user workspaces."
  },
  "security": {
    "data_sensitivity": "confidential",
    "rate_limit_rpm": 120,
    "pii_fields": [
      "client_invoice.client_organization",
      "client_retainer.client_name"
    ],
    "export_enabled": true,
    "deletion_enabled": true,
    "audit_logging": true,
    "encryption_in_transit": true
  },
  "threat_model": {
    "assets": [
      "FolioNote Billing SQLite Database",
      "Client Invoice Records",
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
        "asset": "Client Invoice Data Records",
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
    "primary_chart": "bar",
    "secondary_chart": "metric_card",
    "kpis": [
      {
        "id": "total_entries",
        "label": "Total Client Invoices",
        "unit": "records",
        "calculation": "count(all)",
        "target": null
      },
      {
        "id": "active_entries",
        "label": "Active Status Ratio",
        "unit": "%",
        "calculation": "active / total * 100",
        "target": null
      },
      {
        "id": "verification_score",
        "label": "Audit Score",
        "unit": "%",
        "calculation": "valid / total * 100",
        "target": 98.0
      }
    ],
    "date_filtering": true,
    "export_format": "json"
  },
  "feature_checklist": [
    {
      "id": "feat-core-crud",
      "name": "Client Invoice Lifecycle Management",
      "description": "Create, inspect, update, and remove Client Invoice domain records with persistence.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "User can create a new Client Invoice with required fields.",
        "Database validates input types and persists changes.",
        "Deleted Client Invoice records are safely pruned from the system."
      ],
      "verified_by_test": "test_create_and_query_client_invoice"
    },
    {
      "id": "feat-domain-analytics",
      "name": "Domain KPI & Analytical Visualizations",
      "description": "Real-time visual summaries and KPI computation derived from Client Invoice state.",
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
      "persona": "Independent designers, software consultants, and boutique studio principals",
      "goal": "Initialize workspace and record the first Client Invoice",
      "trigger": "User opens FolioNote Billing for the first time",
      "steps": [
        {
          "step_number": 1,
          "action": "Navigate to Client Invoice Statements",
          "expected_result": "Dashboard loads with empty state guidance or sample seed data."
        },
        {
          "step_number": 2,
          "action": "Click '+ Issue New Invoice'",
          "expected_result": "Input modal opens with validated form controls."
        },
        {
          "step_number": 3,
          "action": "Fill required values and click Save",
          "expected_result": "Record appears instantly in the layout and updates KPI totals."
        }
      ],
      "outcome": "User has an active, verified Client Invoice in their workspace."
    },
    {
      "id": "uj-review-analytics",
      "persona": "Independent designers, software consultants, and boutique studio principals",
      "goal": "Review performance trends, filter by date, and audit status",
      "trigger": "Periodic review routine or operational check-in",
      "steps": [
        {
          "step_number": 1,
          "action": "View Client Invoice Statements charts and KPI cards",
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
    "Every Client Invoice must have a unique identifier and required core attributes.",
    "Numeric metrics (amounts, streaks, scores) must not be negative.",
    "Users may only update or delete records they own unless granted administrative role.",
    "Exported data sets must reflect currently committed database state accurately."
  ]
} as const;
const DESIGN_DIRECTION = {
  "direction_id": "civic_formal",
  "palette": {
    "primary": "#7F1D1D",
    "primary_foreground": "#FFFFFF",
    "accent": "#1E3A8A",
    "neutral_ramp": [
      "#FFFFFF",
      "#F5F5F5",
      "#E5E5E5",
      "#D4D4D4",
      "#A3A3A3",
      "#737373",
      "#525252",
      "#262626",
      "#0A0A0A"
    ],
    "surface": "#FFFFFF",
    "surface_elevated": "#FAFAFA",
    "border": "#525252",
    "text": "#0A0A0A",
    "text_muted": "#404040",
    "focus_ring": "#7F1D1D",
    "success": "#146C43",
    "warning": "#854D0E",
    "danger": "#991B1B"
  },
  "color_mode": "both",
  "typography": {
    "heading_font": "Merriweather",
    "body_font": "Public Sans",
    "mono_font": "IBM Plex Mono",
    "scale_ratio": 1.25
  },
  "shape": {
    "radius_class": "sharp",
    "border_style": "crisp",
    "shadow_style": "none"
  },
  "density": "spacious",
  "motion": "none",
  "iconography": "outline",
  "brand_mark": {
    "kind": "wordmark",
    "glyph_primitive": "book_open",
    "monogram_letters": "FN"
  },
  "copy_voice": "Authoritative, institutional, plain-language guidance with explicit rules.",
  "rationale": "Authoritative Merriweather serif headings, sharp document borders, and deep crimson seals make freelance invoices look like institutional legal statements."
} as const;
const SAMPLE_SEED_DATA: Record<string, EntityRecord[]> = {
  "client_invoice": [
    {
      "id": "inv-2041",
      "invoice_number": "INV-2026-041",
      "client_organization": "Kestrel Robotics Corp.",
      "engagement_scope": "Phase 2 Design System & Telemetry UI Architecture",
      "due_date": "2026-10-28",
      "invoice_amount": 12500.0,
      "payment_state": "Sent - Net 15"
    },
    {
      "id": "inv-2039",
      "invoice_number": "INV-2026-039",
      "client_organization": "Northstar BioLabs",
      "engagement_scope": "September Advisory Retainer & Assay Portal Audit",
      "due_date": "2026-10-05",
      "invoice_amount": 6800.0,
      "payment_state": "Paid in Full"
    },
    {
      "id": "inv-2036",
      "invoice_number": "INV-2026-036",
      "client_organization": "Vellum Publishing House",
      "engagement_scope": "Editorial Search & Typography Migration Milestone",
      "due_date": "2026-09-30",
      "invoice_amount": 4200.0,
      "payment_state": "Overdue Follow-Up"
    }
  ],
  "client_retainer": [
    {
      "id": "ret-1",
      "client_name": "Kestrel Robotics Corp.",
      "billing_cadence": "Monthly Retainer",
      "monthly_cap": 10000.0
    }
  ]
};
const BRAND_SVG_MARKUP = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M3 6C3 6 7 4.5 12 6.5C17 4.5 21 6 21 6V18.5C21 18.5 17 17 12 19C7 17 3 18.5 3 18.5V6Z\" stroke=\"currentColor\" stroke-width=\"2\" fill=\"none\"/><line x1=\"12\" y1=\"6.5\" x2=\"12\" y2=\"19\" stroke=\"currentColor\" stroke-width=\"1.8\"/></svg>";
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
