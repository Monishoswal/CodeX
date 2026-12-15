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
  "app_name": "ShipMate Hackers",
  "product_tagline": "Find your 48-hour hackathon squad, pitch bold prototypes, and claim bounties",
  "domain": {
    "product_kind": "University Hackathon Team Discovery & Project Pitch Feed",
    "archetype": "community_feed",
    "audience": {
      "who": "Student hackers, designers, and ML builders forming 48-hour sprint teams",
      "context_of_use": "High-energy campus hacking hall on laptops and phones",
      "device_likely_used": "hybrid",
      "tech_comfort": "high"
    },
    "core_jobs": [
      "Post and browse live 48-hour hackathon project pitches seeking teammates",
      "Filter student builders by role (Frontend, Rust, ML, Product Design) and track",
      "Check the live hackathon track leaderboard and demo submission countdown"
    ],
    "primary_object": "team_pitch",
    "tone": "playful",
    "data_shape": "feed",
    "needs_automation": false,
    "rationale": "Hackathon team formation thrives on a social pitch feed, skill-badge directory cards, and a live prize-track leaderboard with bold campus energy."
  },
  "entities": [
    {
      "name": "team_pitch",
      "singular_label": "Team Pitch",
      "plural_label": "Team Pitches",
      "fields": [
        {
          "name": "project_title",
          "label": "Project Pitch Name",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "prize_track",
          "label": "Prize Track",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "AI Agents & Tooling",
            "Climate & Hardware",
            "Creative Web & Spatial",
            "Open Source Infrastructure"
          ],
          "default_value": null
        },
        {
          "name": "needed_role",
          "label": "Seeking Teammate Role",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Full-Stack TypeScript",
            "PyTorch / Systems ML",
            "UI/UX & Motion Designer",
            "Embedded / Rust"
          ],
          "default_value": null
        },
        {
          "name": "open_spots",
          "label": "Open Squad Spots",
          "field_type": "integer",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": 2
        },
        {
          "name": "discord_handle",
          "label": "Table / Discord Tag",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        }
      ],
      "relationships": []
    },
    {
      "name": "hacker_profile",
      "singular_label": "Hacker Profile",
      "plural_label": "Hacker Profiles",
      "fields": [
        {
          "name": "hacker_name",
          "label": "Builder Name",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "university",
          "label": "Campus / School",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "primary_stack",
          "label": "Superpower Stack",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "bounty_points",
          "label": "Hackathon Rep Score",
          "field_type": "integer",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": 120
        }
      ],
      "relationships": []
    }
  ],
  "pages": [
    {
      "id": "live-pitch-feed",
      "title": "Live Squad Pitch Feed",
      "route": "/live-pitch-feed",
      "layout": "feed",
      "entities_used": [
        "team_pitch"
      ],
      "primary_actions": [
        "Post Squad Pitch",
        "Filter by Prize Track"
      ],
      "empty_state": {
        "headline": "No Hackathon Pitches Posted Yet",
        "body": "Drop a 60-second pitch for what you're building this weekend and tag the roles your squad needs.",
        "cta_label": "Post First Squad Pitch",
        "cta_action_id": "create_team_pitch"
      }
    },
    {
      "id": "hacker-directory",
      "title": "Free-Agent Builders",
      "route": "/hacker-directory",
      "layout": "card_grid",
      "entities_used": [
        "hacker_profile"
      ],
      "primary_actions": [
        "Create Builder Card"
      ],
      "empty_state": {
        "headline": "No Free-Agent Hackers Listed",
        "body": "Add your builder card so teams can invite you to their table.",
        "cta_label": "Join Builder Directory",
        "cta_action_id": "create_hacker_profile"
      }
    },
    {
      "id": "bounty-leaderboard",
      "title": "Track Leaderboard",
      "route": "/bounty-leaderboard",
      "layout": "leaderboard",
      "entities_used": [
        "hacker_profile"
      ],
      "primary_actions": [
        "Award Mentor Upvote"
      ],
      "empty_state": {
        "headline": "Leaderboard Opens at Kickoff",
        "body": "Register builders and ship checkpoints to climb the campus ranks.",
        "cta_label": "Register Builder",
        "cta_action_id": "create_hacker_profile"
      }
    }
  ],
  "navigation": {
    "pattern": "top_tabs",
    "items": [
      {
        "page_id": "live-pitch-feed",
        "label": "Squad Pitch Feed",
        "icon": "zap"
      },
      {
        "page_id": "hacker-directory",
        "label": "Builder Directory",
        "icon": "users"
      },
      {
        "page_id": "bounty-leaderboard",
        "label": "Leaderboard",
        "icon": "award"
      }
    ]
  },
  "home_page_id": "live-pitch-feed",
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
        "description": "Full administrative control over all ShipMate Hackers data."
      },
      {
        "name": "member",
        "label": "Active Member",
        "permissions": [
          "read",
          "write",
          "export"
        ],
        "description": "Can create and manage personal Team Pitch entries."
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
      "team_pitch"
    ],
    "password_min_length": 10,
    "session_timeout_minutes": 1440,
    "rationale": "Standard session authentication for user workspaces."
  },
  "security": {
    "data_sensitivity": "confidential",
    "rate_limit_rpm": 120,
    "pii_fields": [
      "hacker_profile.hacker_name"
    ],
    "export_enabled": true,
    "deletion_enabled": true,
    "audit_logging": true,
    "encryption_in_transit": true
  },
  "threat_model": {
    "assets": [
      "ShipMate Hackers SQLite Database",
      "Team Pitch Records",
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
        "asset": "Team Pitch Data Records",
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
        "label": "Total Team Pitches",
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
      "name": "Team Pitch Lifecycle Management",
      "description": "Create, inspect, update, and remove Team Pitch domain records with persistence.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "User can create a new Team Pitch with required fields.",
        "Database validates input types and persists changes.",
        "Deleted Team Pitch records are safely pruned from the system."
      ],
      "verified_by_test": "test_create_and_query_team_pitch"
    },
    {
      "id": "feat-domain-analytics",
      "name": "Domain KPI & Analytical Visualizations",
      "description": "Real-time visual summaries and KPI computation derived from Team Pitch state.",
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
      "persona": "Student hackers, designers, and ML builders forming 48-hour sprint teams",
      "goal": "Initialize workspace and record the first Team Pitch",
      "trigger": "User opens ShipMate Hackers for the first time",
      "steps": [
        {
          "step_number": 1,
          "action": "Navigate to Live Squad Pitch Feed",
          "expected_result": "Dashboard loads with empty state guidance or sample seed data."
        },
        {
          "step_number": 2,
          "action": "Click '+ Post Squad Pitch'",
          "expected_result": "Input modal opens with validated form controls."
        },
        {
          "step_number": 3,
          "action": "Fill required values and click Save",
          "expected_result": "Record appears instantly in the layout and updates KPI totals."
        }
      ],
      "outcome": "User has an active, verified Team Pitch in their workspace."
    },
    {
      "id": "uj-review-analytics",
      "persona": "Student hackers, designers, and ML builders forming 48-hour sprint teams",
      "goal": "Review performance trends, filter by date, and audit status",
      "trigger": "Periodic review routine or operational check-in",
      "steps": [
        {
          "step_number": 1,
          "action": "View Live Squad Pitch Feed charts and KPI cards",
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
    "Every Team Pitch must have a unique identifier and required core attributes.",
    "Numeric metrics (amounts, streaks, scores) must not be negative.",
    "Users may only update or delete records they own unless granted administrative role.",
    "Exported data sets must reflect currently committed database state accurately."
  ]
} as const;
const DESIGN_DIRECTION = {
  "direction_id": "campus_energy",
  "palette": {
    "primary": "#1D4ED8",
    "primary_foreground": "#FFFFFF",
    "accent": "#9A4406",
    "neutral_ramp": [
      "#F8FAFF",
      "#EEF2FF",
      "#E0E7FF",
      "#C7D2FE",
      "#94A3B8",
      "#64748B",
      "#475569",
      "#1E293B",
      "#111827"
    ],
    "surface": "#F8FAFF",
    "surface_elevated": "#FFFFFF",
    "border": "#5B6B82",
    "text": "#111827",
    "text_muted": "#374151",
    "focus_ring": "#1D4ED8",
    "success": "#157347",
    "warning": "#92400E",
    "danger": "#B91C1C"
  },
  "color_mode": "both",
  "typography": {
    "heading_font": "Outfit",
    "body_font": "DM Sans",
    "mono_font": "Fira Code",
    "scale_ratio": 1.26
  },
  "shape": {
    "radius_class": "pill",
    "border_style": "crisp",
    "shadow_style": "layered"
  },
  "density": "comfortable",
  "motion": "lively",
  "iconography": "solid",
  "brand_mark": {
    "kind": "geometric_glyph",
    "glyph_primitive": "compass_star",
    "monogram_letters": "SM"
  },
  "copy_voice": "Energetic, collaborative, peer-to-peer student builder language.",
  "rationale": "Electric cobalt primaries, Outfit display type, and pill badges capture the collaborative urgency of a university hackathon pitch floor."
} as const;
const SAMPLE_SEED_DATA: Record<string, EntityRecord[]> = {
  "team_pitch": [
    {
      "id": "pitch-1",
      "project_title": "EchoBraille: Real-Time Haptic Lecture Notes",
      "prize_track": "Climate & Hardware",
      "needed_role": "Embedded / Rust",
      "open_spots": 1,
      "discord_handle": "Table B14 \u00b7 @maya_hw"
    },
    {
      "id": "pitch-2",
      "project_title": "PatchGraph: Autonomous PR Root-Cause Visualizer",
      "prize_track": "AI Agents & Tooling",
      "needed_role": "UI/UX & Motion Designer",
      "open_spots": 2,
      "discord_handle": "Table A04 \u00b7 @devon_ml"
    },
    {
      "id": "pitch-3",
      "project_title": "MeshDrop: Zero-Server Local Campus AirDrop",
      "prize_track": "Open Source Infrastructure",
      "needed_role": "Full-Stack TypeScript",
      "open_spots": 1,
      "discord_handle": "Table C09 \u00b7 @sara_net"
    }
  ],
  "hacker_profile": [
    {
      "id": "hk-1",
      "hacker_name": "Maya Lin",
      "university": "Waterloo Engineering",
      "primary_stack": "Rust, STM32, WebAudio",
      "bounty_points": 340
    },
    {
      "id": "hk-2",
      "hacker_name": "Devon Brooks",
      "university": "Georgia Tech CS",
      "primary_stack": "PyTorch, GraphQL, React",
      "bounty_points": 295
    }
  ]
};
const BRAND_SVG_MARKUP = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" focusable=\"false\"><circle cx=\"12\" cy=\"12\" r=\"8.5\" stroke=\"currentColor\" stroke-width=\"2\" fill=\"none\"/><path d=\"M15.5 8.5L13.5 13.5L8.5 15.5L10.5 10.5L15.5 8.5Z\" stroke=\"currentColor\" stroke-width=\"1.8\" fill=\"none\"/></svg>";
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
