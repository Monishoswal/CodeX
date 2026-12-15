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
  "app_name": "BastionPulse SIEM",
  "product_tagline": "Low-latency security telemetry stream, anomaly triage, and rule containment",
  "domain": {
    "product_kind": "Real-Time Security Telemetry & SIEM Event Log Viewer",
    "archetype": "ops_monitoring",
    "audience": {
      "who": "SOC analysts, incident responders, and infrastructure security engineers",
      "context_of_use": "Low-light security operations center with keyboard-driven triage",
      "device_likely_used": "desktop",
      "tech_comfort": "high"
    },
    "core_jobs": [
      "Tail and filter live security event streams by severity and source host",
      "Investigate suspicious authentication or firewall anomalies in real time",
      "Escalate and track active containment rules across production clusters"
    ],
    "primary_object": "security_event",
    "tone": "technical",
    "data_shape": "time-series",
    "needs_automation": false,
    "rationale": "Security operators triaging live threats in a SOC require a dark, low-glare monospace log stream with command-palette navigation and severity filtering."
  },
  "entities": [
    {
      "name": "security_event",
      "singular_label": "Security Event",
      "plural_label": "Security Events",
      "fields": [
        {
          "name": "timestamp_utc",
          "label": "Timestamp (UTC)",
          "field_type": "datetime",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "severity",
          "label": "Severity",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "CRITICAL",
            "HIGH",
            "WARN",
            "INFO"
          ],
          "default_value": null
        },
        {
          "name": "source_service",
          "label": "Source Host / Service",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "event_signature",
          "label": "Event Signature",
          "field_type": "string",
          "required": true,
          "unique": false,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "source_ip",
          "label": "Origin IP Address",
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
      "name": "detection_rule",
      "singular_label": "Detection Rule",
      "plural_label": "Detection Rules",
      "fields": [
        {
          "name": "rule_code",
          "label": "Rule Identifier",
          "field_type": "string",
          "required": true,
          "unique": true,
          "enum_values": [],
          "default_value": null
        },
        {
          "name": "mitre_tactic",
          "label": "MITRE ATT&CK Tactic",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Initial Access",
            "Privilege Escalation",
            "Credential Access",
            "Exfiltration"
          ],
          "default_value": null
        },
        {
          "name": "enforcement_mode",
          "label": "Enforcement Mode",
          "field_type": "enum",
          "required": true,
          "unique": false,
          "enum_values": [
            "Block & Page",
            "Alert Only",
            "Shadow Audit"
          ],
          "default_value": null
        }
      ],
      "relationships": []
    }
  ],
  "pages": [
    {
      "id": "live-telemetry-stream",
      "title": "Live Telemetry Stream",
      "route": "/live-telemetry-stream",
      "layout": "log_stream",
      "entities_used": [
        "security_event"
      ],
      "primary_actions": [
        "Ingest Telemetry Event",
        "Isolate Host"
      ],
      "empty_state": {
        "headline": "Telemetry Stream Listening on All Collectors",
        "body": "No security events match the active severity filter. Emit a test event or broaden your query window.",
        "cta_label": "Emit Test Security Event",
        "cta_action_id": "create_security_event"
      }
    },
    {
      "id": "incident-timeline",
      "title": "Attack Chain Timeline",
      "route": "/incident-timeline",
      "layout": "timeline",
      "entities_used": [
        "security_event"
      ],
      "primary_actions": [
        "Correlate IOCs",
        "Log Incident Event"
      ],
      "empty_state": {
        "headline": "No Active Incident Chains",
        "body": "Correlated high-severity events will appear chronologically here.",
        "cta_label": "Record Incident Event",
        "cta_action_id": "create_security_event"
      }
    },
    {
      "id": "detection-rules",
      "title": "Detection Rules Matrix",
      "route": "/detection-rules",
      "layout": "data_table_with_filters",
      "entities_used": [
        "detection_rule"
      ],
      "primary_actions": [
        "Deploy Detection Rule"
      ],
      "empty_state": {
        "headline": "No Custom Detection Rules Armed",
        "body": "Author a MITRE ATT&CK rule to flag anomalous authentication patterns.",
        "cta_label": "Author Detection Rule",
        "cta_action_id": "create_detection_rule"
      }
    }
  ],
  "navigation": {
    "pattern": "command_palette_plus_minimal_top",
    "items": [
      {
        "page_id": "live-telemetry-stream",
        "label": "Telemetry Stream",
        "icon": "terminal"
      },
      {
        "page_id": "incident-timeline",
        "label": "Attack Timeline",
        "icon": "activity"
      },
      {
        "page_id": "detection-rules",
        "label": "Detection Rules",
        "icon": "shield"
      }
    ]
  },
  "home_page_id": "live-telemetry-stream",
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
        "description": "Full administrative control over all BastionPulse SIEM data."
      },
      {
        "name": "member",
        "label": "Active Member",
        "permissions": [
          "read",
          "write",
          "export"
        ],
        "description": "Can create and manage personal Security Event entries."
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
      "security_event"
    ],
    "password_min_length": 10,
    "session_timeout_minutes": 1440,
    "rationale": "Standard session authentication for user workspaces."
  },
  "security": {
    "data_sensitivity": "confidential",
    "rate_limit_rpm": 120,
    "pii_fields": [
      "security_event.id"
    ],
    "export_enabled": true,
    "deletion_enabled": true,
    "audit_logging": true,
    "encryption_in_transit": true
  },
  "threat_model": {
    "assets": [
      "BastionPulse SIEM SQLite Database",
      "Security Event Records",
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
        "asset": "Security Event Data Records",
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
        "label": "Total Security Events",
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
      "name": "Security Event Lifecycle Management",
      "description": "Create, inspect, update, and remove Security Event domain records with persistence.",
      "tier": "essential",
      "status": "Verified",
      "acceptance_criteria": [
        "User can create a new Security Event with required fields.",
        "Database validates input types and persists changes.",
        "Deleted Security Event records are safely pruned from the system."
      ],
      "verified_by_test": "test_create_and_query_security_event"
    },
    {
      "id": "feat-domain-analytics",
      "name": "Domain KPI & Analytical Visualizations",
      "description": "Real-time visual summaries and KPI computation derived from Security Event state.",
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
      "persona": "SOC analysts, incident responders, and infrastructure security engineers",
      "goal": "Initialize workspace and record the first Security Event",
      "trigger": "User opens BastionPulse SIEM for the first time",
      "steps": [
        {
          "step_number": 1,
          "action": "Navigate to Live Telemetry Stream",
          "expected_result": "Dashboard loads with empty state guidance or sample seed data."
        },
        {
          "step_number": 2,
          "action": "Click '+ Ingest Telemetry Event'",
          "expected_result": "Input modal opens with validated form controls."
        },
        {
          "step_number": 3,
          "action": "Fill required values and click Save",
          "expected_result": "Record appears instantly in the layout and updates KPI totals."
        }
      ],
      "outcome": "User has an active, verified Security Event in their workspace."
    },
    {
      "id": "uj-review-analytics",
      "persona": "SOC analysts, incident responders, and infrastructure security engineers",
      "goal": "Review performance trends, filter by date, and audit status",
      "trigger": "Periodic review routine or operational check-in",
      "steps": [
        {
          "step_number": 1,
          "action": "View Live Telemetry Stream charts and KPI cards",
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
    "Every Security Event must have a unique identifier and required core attributes.",
    "Numeric metrics (amounts, streaks, scores) must not be negative.",
    "Users may only update or delete records they own unless granted administrative role.",
    "Exported data sets must reflect currently committed database state accurately."
  ]
} as const;
const DESIGN_DIRECTION = {
  "direction_id": "console_dark",
  "palette": {
    "primary": "#14B8A6",
    "primary_foreground": "#081018",
    "accent": "#FBBF24",
    "neutral_ramp": [
      "#0B0F17",
      "#111827",
      "#1F2937",
      "#374151",
      "#4B5563",
      "#6B7280",
      "#9CA3AF",
      "#D1D5DB",
      "#F9FAFB"
    ],
    "surface": "#0B0F17",
    "surface_elevated": "#141C2B",
    "border": "#64748B",
    "text": "#F1F5F9",
    "text_muted": "#94A3B8",
    "focus_ring": "#14B8A6",
    "success": "#34D399",
    "warning": "#FBBF24",
    "danger": "#F87171"
  },
  "color_mode": "dark",
  "typography": {
    "heading_font": "Space Grotesk",
    "body_font": "Inter",
    "mono_font": "JetBrains Mono",
    "scale_ratio": 1.18
  },
  "shape": {
    "radius_class": "sharp",
    "border_style": "hairline",
    "shadow_style": "none"
  },
  "density": "compact",
  "motion": "none",
  "iconography": "outline",
  "brand_mark": {
    "kind": "geometric_glyph",
    "glyph_primitive": "shield_crest",
    "monogram_letters": "BP"
  },
  "copy_voice": "Terse, technical, operator-grade telemetry terminology (severity, source, ack).",
  "rationale": "Near-black carbon surfaces, JetBrains Mono timestamps, and high-visibility teal/amber severity badges prevent eye strain in 24/7 SOC rooms."
} as const;
const SAMPLE_SEED_DATA: Record<string, EntityRecord[]> = {
  "security_event": [
    {
      "id": "evt-901",
      "timestamp_utc": "2026-10-13T04:12:09Z",
      "severity": "CRITICAL",
      "source_service": "auth-gateway-prod-02",
      "event_signature": "SSH brute-force burst (48 failed root attempts in 10s)",
      "source_ip": "198.51.100.74"
    },
    {
      "id": "evt-902",
      "timestamp_utc": "2026-10-13T04:14:22Z",
      "severity": "HIGH",
      "source_service": "k8s-ingress-us-east",
      "event_signature": "WAF blocked SQL union injection payload on /v2/checkout",
      "source_ip": "203.0.113.19"
    },
    {
      "id": "evt-903",
      "timestamp_utc": "2026-10-13T04:15:01Z",
      "severity": "WARN",
      "source_service": "iam-token-issuer",
      "event_signature": "Unusual cross-region OAuth refresh token rotation",
      "source_ip": "192.0.2.118"
    }
  ],
  "detection_rule": [
    {
      "id": "rule-01",
      "rule_code": "SIG-AUTH-409",
      "mitre_tactic": "Credential Access",
      "enforcement_mode": "Block & Page"
    }
  ]
};
const BRAND_SVG_MARKUP = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M12 3L19 6V11.5C19 16 15.8 19.6 12 21C8.2 19.6 5 16 5 11.5V6L12 3Z\" stroke=\"currentColor\" stroke-width=\"2\" fill=\"none\"/><circle cx=\"12\" cy=\"11.5\" r=\"2.2\" fill=\"currentColor\"/></svg>";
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
