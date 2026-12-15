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
  "app_name": "MiseEnPlace Larder",
  "product_tagline": "Kitchen par-level tracking, walk-in cooler lots, and purveyor restock orders",
  "domain": {
    "product_kind": "Restaurant Kitchen Pantry, Cold-Storage & Purveyor Stock Manager",
    "archetype": "inventory_stock",
    "audience": {
      "who": "Executive chefs, sous chefs, and kitchen purchasing managers",
      "context_of_use": "Walk-in cooler par checks and prep-line restock ordering",
      "device_likely_used": "tablet",
      "tech_comfort": "medium"
    },
    "core_jobs": [
      "Inspect ingredient par levels, cold-storage stations, and lot freshness in split view",
      "Flag low-stock perishables and place next-morning purveyor restock orders",
      "Track station prep depletion across produce, butcher, and dry pantry"
    ],
    "primary_object": "pantry_ingredient",
    "tone": "crafted",
    "data_shape": "relational",
    "needs_automation": false,
    "rationale": "Chefs walking the line with a tablet need a split master-detail pantry inspector and restock kanban board in warm culinary earth tones."
  },
  "entities": [
    {
      "name": "pantry_ingredient",
      "singular_label": "Pantry Ingredient",
      "plural_label": "Pantry Ingredients",
      "fields": [
        {
          "name": "ingredient_name",
          "label": "Ingredient Name",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "kitchen_station",
          "label": "Storage Station",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Walk-In Produce",
            "Butcher & Seafood",
            "Dairy & Pastry Cooler",
            "Dry Larder"
          ],
          "default_value": null
        },
        {
          "name": "on_hand_qty",
          "label": "On-Hand Quantity",
          "field_type": "float",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "par_target",
          "label": "Par Target",
          "field_type": "float",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "stock_status",
          "label": "Stock Status",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "At Par",
            "Order Tonight",
            "Critical 86 Risk"
          ],
          "default_value": null
        }
      ],
      "relationships": []
    },
    {
      "name": "purveyor_order",
      "singular_label": "Purveyor Order",
      "plural_label": "Purveyor Orders",
      "fields": [
        {
          "name": "purveyor_name",
          "label": "Farm / Purveyor",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "delivery_window",
          "label": "Delivery Dock Window",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "05:30 AM Dock",
            "08:00 AM Produce",
            "11:00 AM Specialty"
          ],
          "default_value": null
        },
        {
          "name": "order_total",
          "label": "Estimated Invoice",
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
      "id": "larder-inspector",
      "title": "Walk-In Larder Inspector",
      "route": "/larder-inspector",
      "layout": "master_detail",
      "entities_used": [
        "pantry_ingredient"
      ],
      "primary_actions": [
        "Log Par Count",
        "Flag 86 Risk"
      ],
      "empty_state": {
        "headline": "Walk-In Larder Sheet Is Empty",
        "body": "Add your first produce, butcher, or dry-larder ingredient with its daily par target to start pre-service stock checks.",
        "cta_label": "Add First Ingredient",
        "cta_action_id": "create_pantry_ingredient"
      }
    },
    {
      "id": "restock-board",
      "title": "Nightly Restock Board",
      "route": "/restock-board",
      "layout": "kanban_board",
      "entities_used": [
        "pantry_ingredient"
      ],
      "primary_actions": [
        "Move to Tonight's Order"
      ],
      "empty_state": {
        "headline": "All Kitchen Stations Are At Par",
        "body": "Items below par target automatically appear in the nightly order lane.",
        "cta_label": "Record Ingredient Count",
        "cta_action_id": "create_pantry_ingredient"
      }
    },
    {
      "id": "purveyor-deliveries",
      "title": "Purveyor Dock Schedule",
      "route": "/purveyor-deliveries",
      "layout": "data_table_with_filters",
      "entities_used": [
        "purveyor_order"
      ],
      "primary_actions": [
        "Schedule Purveyor PO"
      ],
      "empty_state": {
        "headline": "No Morning Dock Deliveries Scheduled",
        "body": "Create a purveyor purchase order for tomorrow's 5:30 AM kitchen receiving.",
        "cta_label": "Create Purveyor PO",
        "cta_action_id": "create_purveyor_order"
      }
    }
  ],
  "navigation": {
    "pattern": "split_master_detail",
    "items": [
      {
        "page_id": "larder-inspector",
        "label": "Larder Inspector",
        "icon": "utensils"
      },
      {
        "page_id": "restock-board",
        "label": "Restock Lanes",
        "icon": "kanban"
      },
      {
        "page_id": "purveyor-deliveries",
        "label": "Purveyor Dock",
        "icon": "truck"
      }
    ]
  },
  "home_page_id": "larder-inspector",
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
        "description": "Full administrative control over all MiseEnPlace Larder data."
      },
      {
        "name": "member",
        "label": "Active Member",
        "permissions": [
          "read",
          "write",
          "export"
        ],
        "description": "Can create and manage personal Pantry Ingredient entries."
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
      "pantry_ingredient"
    ],
    "password_min_length": 10,
    "session_timeout_minutes": 1440,
    "rationale": "Standard session authentication for user workspaces."
  },
  "security": {
    "data_sensitivity": "confidential",
    "rate_limit_rpm": 120,
    "pii_fields": [
      "pantry_ingredient.ingredient_name",
      "purveyor_order.purveyor_name"
    ],
    "export_enabled": true,
    "deletion_enabled": true,
    "audit_logging": true,
    "encryption_in_transit": true
  },
  "threat_model": {
    "assets": [
      "MiseEnPlace Larder SQLite Database",
      "Pantry Ingredient Records",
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
        "asset": "Pantry Ingredient Data Records",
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
    "secondary_chart": "donut",
    "kpis": [
      {
        "id": "primary_volume",
        "label": "Total Pantry Ingredients",
        "unit": "items",
        "calculation": "count(all)",
        "target": null
      },
      {
        "id": "utilization",
        "label": "Capacity Utilization",
        "unit": "%",
        "calculation": "active / capacity * 100",
        "target": 85.0
      },
      {
        "id": "flagged_records",
        "label": "Attention Required",
        "unit": "flags",
        "calculation": "count(status_alert)",
        "target": null
      }
    ],
    "date_filtering": true,
    "export_format": "json"
  },
  "feature_checklist": [
    {
      "id": "feat-core-crud",
      "name": "Pantry Ingredient Lifecycle Management",
      "description": "Create, inspect, update, and remove Pantry Ingredient domain records with persistence.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "User can create a new Pantry Ingredient with required fields.",
        "Database validates input types and persists changes.",
        "Deleted Pantry Ingredient records are safely pruned from the system."
      ],
      "verified_by_test": "test_create_and_query_pantry_ingredient"
    },
    {
      "id": "feat-domain-analytics",
      "name": "Domain KPI & Analytical Visualizations",
      "description": "Real-time visual summaries and KPI computation derived from Pantry Ingredient state.",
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
      "persona": "Executive chefs, sous chefs, and kitchen purchasing managers",
      "goal": "Initialize workspace and record the first Pantry Ingredient",
      "trigger": "User opens MiseEnPlace Larder for the first time",
      "steps": [
        {
          "step_number": 1,
          "action": "Navigate to Walk-In Larder Inspector",
          "expected_result": "Dashboard loads with empty state guidance or sample seed data."
        },
        {
          "step_number": 2,
          "action": "Click '+ Log Par Count'",
          "expected_result": "Input modal opens with validated form controls."
        },
        {
          "step_number": 3,
          "action": "Fill required values and click Save",
          "expected_result": "Record appears instantly in the layout and updates KPI totals."
        }
      ],
      "outcome": "User has an active, verified Pantry Ingredient in their workspace."
    },
    {
      "id": "uj-review-analytics",
      "persona": "Executive chefs, sous chefs, and kitchen purchasing managers",
      "goal": "Review performance trends, filter by date, and audit status",
      "trigger": "Periodic review routine or operational check-in",
      "steps": [
        {
          "step_number": 1,
          "action": "View Walk-In Larder Inspector charts and KPI cards",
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
    "Every Pantry Ingredient must have a unique identifier and required core attributes.",
    "Numeric metrics (amounts, streaks, scores) must not be negative.",
    "Users may only update or delete records they own unless granted administrative role.",
    "Exported data sets must reflect currently committed database state accurately."
  ]
} as const;
const DESIGN_DIRECTION = {
  "direction_id": "studio_craft",
  "palette": {
    "primary": "#4D6B14",
    "primary_foreground": "#FFFFFF",
    "accent": "#3B5D11",
    "neutral_ramp": [
      "#F7F4EF",
      "#EFEAE1",
      "#E0D7C8",
      "#C7B9A5",
      "#9E8E78",
      "#736552",
      "#524637",
      "#362C21",
      "#211A14"
    ],
    "surface": "#F7F4EF",
    "surface_elevated": "#FFFFFF",
    "border": "#706250",
    "text": "#211A14",
    "text_muted": "#4A3F31",
    "focus_ring": "#4D6B14",
    "success": "#28662B",
    "warning": "#854D0E",
    "danger": "#9E1C1C"
  },
  "color_mode": "light",
  "typography": {
    "heading_font": "Playfair Display",
    "body_font": "DM Sans",
    "mono_font": "JetBrains Mono",
    "scale_ratio": 1.32
  },
  "shape": {
    "radius_class": "round",
    "border_style": "hairline",
    "shadow_style": "soft"
  },
  "density": "spacious",
  "motion": "subtle",
  "iconography": "duotone",
  "brand_mark": {
    "kind": "wordmark",
    "glyph_primitive": "cube_iso",
    "monogram_letters": "MP"
  },
  "copy_voice": "Crafted, tactile, culinary/editorial precision focused on stock provenance.",
  "rationale": "Herb-olive and terracotta tones paired with Playfair Display headings and split master-detail inspection fit a culinary larder and prep kitchen."
} as const;
const SAMPLE_SEED_DATA: Record<string, EntityRecord[]> = {
  "pantry_ingredient": [
    {
      "id": "ing-1",
      "ingredient_name": "San Marzano DOP Tomatoes (#10 Can)",
      "kitchen_station": "Dry Larder",
      "on_hand_qty": 6.0,
      "par_target": 18.0,
      "stock_status": "Order Tonight"
    },
    {
      "id": "ing-2",
      "ingredient_name": "Wild Halibut Fillet (Portioned 180g)",
      "kitchen_station": "Butcher & Seafood",
      "on_hand_qty": 4.0,
      "par_target": 24.0,
      "stock_status": "Critical 86 Risk"
    },
    {
      "id": "ing-3",
      "ingredient_name": "Cultured Normandy Unsalted Butter (kg)",
      "kitchen_station": "Dairy & Pastry Cooler",
      "on_hand_qty": 15.0,
      "par_target": 14.0,
      "stock_status": "At Par"
    }
  ],
  "purveyor_order": [
    {
      "id": "po-1",
      "purveyor_name": "Harbor Dayboat Fishery",
      "delivery_window": "05:30 AM Dock",
      "order_total": 685.0
    },
    {
      "id": "po-2",
      "purveyor_name": "Valle Verde Organic Growers",
      "delivery_window": "08:00 AM Produce",
      "order_total": 412.5
    }
  ]
};
const BRAND_SVG_MARKUP = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M12 3L20 7.5V16.5L12 21L4 16.5V7.5L12 3Z\" stroke=\"currentColor\" stroke-width=\"2\" fill=\"none\"/><path d=\"M4 7.5L12 12L20 7.5M12 12V21\" stroke=\"currentColor\" stroke-width=\"1.8\" fill=\"none\"/></svg>";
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
