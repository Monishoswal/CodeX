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
  "app_name": "SteadyCadence Rituals",
  "product_tagline": "Unhurried daily habit check-ins, streak heatmaps, and mindful reflection",
  "domain": {
    "product_kind": "Personal Daily Habit & Ritual Consistency Tracker",
    "archetype": "habit_or_goal_tracker",
    "audience": {
      "who": "Mindful individuals building sustainable morning and evening routines",
      "context_of_use": "Calm morning check-in on laptop or phone with coffee",
      "device_likely_used": "hybrid",
      "tech_comfort": "medium"
    },
    "core_jobs": [
      "Check off today's rituals in one click from the daily checklist",
      "Review multi-week streak momentum and consistency heatmaps",
      "Reflect on ritual cues, target cadence, and personal notes"
    ],
    "primary_object": "habit_ritual",
    "tone": "calm",
    "data_shape": "time-series",
    "needs_automation": false,
    "rationale": "A personal habit tracker revolves around a frictionless daily ritual checklist and visual streak momentum rather than file uploads or enterprise tables."
  },
  "entities": [
    {
      "name": "habit_ritual",
      "singular_label": "Habit Ritual",
      "plural_label": "Habit Rituals",
      "fields": [
        {
          "name": "ritual_name",
          "label": "Ritual Title",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "time_of_day",
          "label": "Time of Day",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Morning",
            "Midday",
            "Evening",
            "Anytime"
          ],
          "default_value": null
        },
        {
          "name": "current_streak",
          "label": "Current Streak (Days)",
          "field_type": "integer",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": 1
        },
        {
          "name": "completed_today",
          "label": "Completed Today",
          "field_type": "boolean",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": false
        },
        {
          "name": "cue_prompt",
          "label": "Trigger Cue",
          "field_type": "string",
          "required": false,
          "unique": false,
          "enum_values": [],
          "default_value": null
        }
      ],
      "relationships": []
    },
    {
      "name": "reflection_note",
      "singular_label": "Reflection Note",
      "plural_label": "Reflection Notes",
      "fields": [
        {
          "name": "entry_date",
          "label": "Reflection Date",
          "field_type": "date",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "energy_level",
          "label": "Focus & Energy Level",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Rested",
            "Steady",
            "Stretched",
            "Recharging"
          ],
          "default_value": null
        },
        {
          "name": "gratitude_takeaway",
          "label": "Daily Takeaway",
          "field_type": "text",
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
      "id": "today-rituals",
      "title": "Today's Ritual Checklist",
      "route": "/today-rituals",
      "layout": "checklist_today",
      "entities_used": [
        "habit_ritual"
      ],
      "primary_actions": [
        "Complete Ritual",
        "Add New Ritual"
      ],
      "empty_state": {
        "headline": "Your Daily Ritual Canvas Is Quiet",
        "body": "Start small with one anchor habit for your morning or evening routine and check it off with a single tap each day.",
        "cta_label": "Create First Habit Ritual",
        "cta_action_id": "create_habit_ritual"
      }
    },
    {
      "id": "streak-heatmap",
      "title": "Consistency Heatmap & Streaks",
      "route": "/streak-heatmap",
      "layout": "heatmap_streaks",
      "entities_used": [
        "habit_ritual"
      ],
      "primary_actions": [
        "Log Ritual Check-In",
        "Adjust Cadence"
      ],
      "empty_state": {
        "headline": "No Streak Cells Logged Yet",
        "body": "Complete your first daily ritual to light up your consistency grid.",
        "cta_label": "Add Habit to Track",
        "cta_action_id": "create_habit_ritual"
      }
    },
    {
      "id": "mindful-journal",
      "title": "Mindful Reflections",
      "route": "/mindful-journal",
      "layout": "feed",
      "entities_used": [
        "reflection_note"
      ],
      "primary_actions": [
        "Write Evening Reflection"
      ],
      "empty_state": {
        "headline": "No Reflection Notes Written Yet",
        "body": "Capture a two-sentence note on what helped you stay consistent today.",
        "cta_label": "Write First Reflection",
        "cta_action_id": "create_reflection_note"
      }
    }
  ],
  "navigation": {
    "pattern": "sidebar",
    "items": [
      {
        "page_id": "today-rituals",
        "label": "Today's Rituals",
        "icon": "check-square"
      },
      {
        "page_id": "streak-heatmap",
        "label": "Streak Heatmap",
        "icon": "flame"
      },
      {
        "page_id": "mindful-journal",
        "label": "Reflections",
        "icon": "book-open"
      }
    ]
  },
  "home_page_id": "today-rituals",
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
        "description": "Full administrative control over all SteadyCadence Rituals data."
      },
      {
        "name": "member",
        "label": "Active Member",
        "permissions": [
          "read",
          "write",
          "export"
        ],
        "description": "Can create and manage personal Habit Ritual entries."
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
      "habit_ritual"
    ],
    "password_min_length": 10,
    "session_timeout_minutes": 1440,
    "rationale": "Standard session authentication for user workspaces."
  },
  "security": {
    "data_sensitivity": "confidential",
    "rate_limit_rpm": 120,
    "pii_fields": [
      "habit_ritual.ritual_name"
    ],
    "export_enabled": true,
    "deletion_enabled": true,
    "audit_logging": true,
    "encryption_in_transit": true
  },
  "threat_model": {
    "assets": [
      "SteadyCadence Rituals SQLite Database",
      "Habit Ritual Records",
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
        "asset": "Habit Ritual Data Records",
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
    "primary_chart": "heatmap",
    "secondary_chart": "progress_ring",
    "kpis": [
      {
        "id": "active_streak",
        "label": "Longest Active Streak",
        "unit": "days",
        "calculation": "max(streak_days)",
        "target": null
      },
      {
        "id": "completion_ratio",
        "label": "Today Completion",
        "unit": "%",
        "calculation": "done / total * 100",
        "target": 100.0
      },
      {
        "id": "tracked_rituals",
        "label": "Tracked Rituals",
        "unit": "rituals",
        "calculation": "count(rituals)",
        "target": null
      }
    ],
    "date_filtering": true,
    "export_format": "json"
  },
  "feature_checklist": [
    {
      "id": "feat-core-crud",
      "name": "Habit Ritual Lifecycle Management",
      "description": "Create, inspect, update, and remove Habit Ritual domain records with persistence.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "User can create a new Habit Ritual with required fields.",
        "Database validates input types and persists changes.",
        "Deleted Habit Ritual records are safely pruned from the system."
      ],
      "verified_by_test": "test_create_and_query_habit_ritual"
    },
    {
      "id": "feat-domain-analytics",
      "name": "Domain KPI & Analytical Visualizations",
      "description": "Real-time visual summaries and KPI computation derived from Habit Ritual state.",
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
      "persona": "Mindful individuals building sustainable morning and evening routines",
      "goal": "Initialize workspace and record the first Habit Ritual",
      "trigger": "User opens SteadyCadence Rituals for the first time",
      "steps": [
        {
          "step_number": 1,
          "action": "Navigate to Today's Ritual Checklist",
          "expected_result": "Dashboard loads with empty state guidance or sample seed data."
        },
        {
          "step_number": 2,
          "action": "Click '+ Complete Ritual'",
          "expected_result": "Input modal opens with validated form controls."
        },
        {
          "step_number": 3,
          "action": "Fill required values and click Save",
          "expected_result": "Record appears instantly in the layout and updates KPI totals."
        }
      ],
      "outcome": "User has an active, verified Habit Ritual in their workspace."
    },
    {
      "id": "uj-review-analytics",
      "persona": "Mindful individuals building sustainable morning and evening routines",
      "goal": "Review performance trends, filter by date, and audit status",
      "trigger": "Periodic review routine or operational check-in",
      "steps": [
        {
          "step_number": 1,
          "action": "View Today's Ritual Checklist charts and KPI cards",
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
    "Every Habit Ritual must have a unique identifier and required core attributes.",
    "Numeric metrics (amounts, streaks, scores) must not be negative.",
    "Users may only update or delete records they own unless granted administrative role.",
    "Exported data sets must reflect currently committed database state accurately."
  ]
} as const;
const DESIGN_DIRECTION = {
  "direction_id": "editorial_calm",
  "palette": {
    "primary": "#245436",
    "primary_foreground": "#FFFFFF",
    "accent": "#8F4B28",
    "neutral_ramp": [
      "#FBF9F5",
      "#F3EFE6",
      "#E5DEC9",
      "#C9BFA3",
      "#9C9178",
      "#6E6552",
      "#4B4537",
      "#2D2920",
      "#1C241E"
    ],
    "surface": "#FBF9F5",
    "surface_elevated": "#FFFFFF",
    "border": "#6B6250",
    "text": "#1C241E",
    "text_muted": "#4B4537",
    "focus_ring": "#245436",
    "success": "#1B6E32",
    "warning": "#8A4F00",
    "danger": "#A81818"
  },
  "color_mode": "light",
  "typography": {
    "heading_font": "Fraunces",
    "body_font": "Source Sans 3",
    "mono_font": "JetBrains Mono",
    "scale_ratio": 1.28
  },
  "shape": {
    "radius_class": "soft",
    "border_style": "hairline",
    "shadow_style": "soft"
  },
  "density": "spacious",
  "motion": "subtle",
  "iconography": "outline",
  "brand_mark": {
    "kind": "geometric_glyph",
    "glyph_primitive": "leaf_arch",
    "monogram_letters": "SC"
  },
  "copy_voice": "Encouraging, reflective, unhurried short sentences that celebrate consistency.",
  "rationale": "Warm paper tones, Fraunces literary serif headings, and forest green accents turn daily habit tracking into a calm, judgment-free ritual."
} as const;
const SAMPLE_SEED_DATA: Record<string, EntityRecord[]> = {
  "habit_ritual": [
    {
      "id": "hab-1",
      "ritual_name": "20 Minutes Morning Reading (No Screens)",
      "time_of_day": "Morning",
      "current_streak": 14,
      "completed_today": true,
      "cue_prompt": "Right after pouring morning coffee"
    },
    {
      "id": "hab-2",
      "ritual_name": "Outdoor Mobility & Sunlight Walk",
      "time_of_day": "Midday",
      "current_streak": 9,
      "completed_today": false,
      "cue_prompt": "Before opening afternoon messages"
    },
    {
      "id": "hab-3",
      "ritual_name": "Evening Digital Sunset & Gratitude Note",
      "time_of_day": "Evening",
      "current_streak": 21,
      "completed_today": true,
      "cue_prompt": "At 9:30 PM lamp dimming"
    }
  ],
  "reflection_note": [
    {
      "id": "ref-1",
      "entry_date": "2026-10-12",
      "energy_level": "Rested",
      "gratitude_takeaway": "Leaving the phone in the hallway made morning reading effortless."
    }
  ]
};
const BRAND_SVG_MARKUP = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M6 18C6 10 12 6 18 6C18 12 14 18 6 18Z\" stroke=\"currentColor\" stroke-width=\"2\" fill=\"none\"/><path d=\"M6 18L14 10\" stroke=\"currentColor\" stroke-width=\"1.8\"/></svg>";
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
