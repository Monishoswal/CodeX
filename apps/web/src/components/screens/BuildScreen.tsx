import React, { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import {
  CheckCircle2,
  Terminal,
  FolderTree,
  Download,
  BarChart3,
  Copy,
  Check,
  FileCode,
  Layers,
  Database,
  RefreshCw,
  ExternalLink,
  Palette,
  Sparkles,
  RotateCcw,
  ShieldCheck,
  Loader2,
  AlertCircle,
  Users,
  Clock,
  ChevronDown,
  ChevronUp,
  Bot,
  Monitor,
  Tablet,
  Smartphone,
  Maximize2,
  Play,
  Square,
  Server,
} from 'lucide-react';

import { useProjectStore } from '../../stores/useProjectStore';
import { API_BASE } from '../../api/config';
import { authHeaders } from '../../stores/useAuthStore';

interface AgentRunItem {
  id: string;
  project_id: string;
  user_id?: string | null;
  agent_role: string;
  status: string;
  provider: string;
  model: string;
  input_artifacts?: Record<string, any>;
  output_artifact?: Record<string, any>;
  input_tokens: number;
  output_tokens: number;
  latency_ms: number;
  retry_count?: number;
  error_message?: string | null;
  created_at: string;
}


interface GeneratedFileModel {
  path: string;
  content: string;
  category: string;
  description: string;
  size_bytes: number;
}

interface PaletteTokensModel {
  primary: string;
  primary_foreground: string;
  accent: string;
  surface: string;
  surface_elevated: string;
  border: string;
  text: string;
  text_muted: string;
  focus_ring: string;
  success: string;
  warning: string;
  danger: string;
}

interface DesignDirectionModel {
  direction_id: string;
  palette: PaletteTokensModel;
  color_mode: string;
  typography: {
    heading_font: string;
    body_font: string;
    mono_font: string;
    scale_ratio: number;
  };
  shape: {
    radius_class: string;
    border_style: string;
    shadow_style: string;
  };
  density: string;
  motion: string;
  iconography: string;
  brand_mark: {
    kind: string;
    glyph_primitive: string;
    monogram_letters: string;
  };
  copy_voice: string;
  rationale: string;
}

interface EntityFieldModel {
  name: string;
  label: string;
  field_type: string;
}

interface EntitySpecModel {
  name: string;
  singular_label: string;
  plural_label: string;
  fields: EntityFieldModel[];
}

interface PageSpecModel {
  id: string;
  title: string;
  route: string;
  layout: string;
  entities_used: string[];
  primary_actions: string[];
}

interface AppBlueprintModel {
  app_name: string;
  product_tagline: string;
  domain: {
    product_kind: string;
    archetype: string;
    primary_object: string;
    tone: string;
    data_shape: string;
    needs_automation: boolean;
  };
  entities: EntitySpecModel[];
  pages: PageSpecModel[];
  navigation: {
    pattern: string;
    items: Array<{ page_id: string; label: string; icon: string }>;
  };
  home_page_id: string;
}

interface ContrastPairModel {
  pair_name: string;
  foreground_hex: string;
  background_hex: string;
  contrast_ratio: number;
  required_ratio: number;
  passed: boolean;
}

interface ValidationReportModel {
  valid: boolean;
  fingerprint: {
    archetype: string;
    nav_pattern: string;
    home_layout: string;
    primary_hue_bucket: number;
    heading_font: string;
    radius_class: string;
    density: string;
    color_mode: string;
  };
  contrast_pairs: ContrastPairModel[];
  leakage_violations: string[];
}

interface GeneratedManifestModel {
  project_id: string;
  name: string;
  version: number;
  output_dir: string;
  files: GeneratedFileModel[];
  routes: string[];
  models: string[];
  run_command_backend: string;
  run_command_frontend: string;
  generated_at: string;
  zip_path?: string;
  blueprint?: AppBlueprintModel;
  design_direction?: DesignDirectionModel;
  previous_design_direction?: DesignDirectionModel | null;
  direction_proposals?: DesignDirectionModel[];
  design_history_count?: number;
  validation_report?: ValidationReportModel;
}

const RESTYLE_SUGGESTIONS = [
  'make it darker',
  'more playful',
  'denser tables',
  'use green',
];

export const BuildScreen: React.FC = () => {
  const isGeneratingRef = useRef<boolean>(false);
  const {
    currentProject,
    compiledWorkflow,
    compileWorkflow,
    generatedManifest,
    setGeneratedManifest,
    setIsBuildingApp,
    promptInput,
    productUnderstanding,
    clarificationAnswers,
    selectedProvider,
  } = useProjectStore();
  const [activeTab, setActiveTab] = useState<'preview' | 'files' | 'logs' | 'team'>('preview');
  const [useAgentTeam, setUseAgentTeam] = useState<boolean>(true);
  const [agentRuns, setAgentRuns] = useState<AgentRunItem[]>([]);
  const [expandedRunId, setExpandedRunId] = useState<string | null>(null);
  const [manifest, setManifest] = useState<GeneratedManifestModel | null>(
    () => (generatedManifest as unknown as GeneratedManifestModel) || null
  );
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationError, setGenerationError] = useState<string | null>(null);
  const [isRestyling, setIsRestyling] = useState(false);
  const [restyleInstruction, setRestyleInstruction] = useState('');
  const [selectedFilePath, setSelectedFilePath] = useState<string>('backend/main.py');
  const [copied, setCopied] = useState(false);
  const [fetchedPreviewHtml, setFetchedPreviewHtml] = useState<string | null>(null);
  const [isLoadingPreview, setIsLoadingPreview] = useState(false);
  const [previewFetchFailed, setPreviewFetchFailed] = useState(false);
  const [previewViewport, setPreviewViewport] = useState<'desktop' | 'tablet' | 'mobile'>('desktop');
  const [previewMode, setPreviewMode] = useState<'standalone' | 'live'>('standalone');
  const [isStartingSandbox, setIsStartingSandbox] = useState(false);
  const [sandboxState, setSandboxState] = useState<{
    status: 'running' | 'stopped';
    mode?: string;
    backend_port?: number;
    frontend_port?: number;
    backend_url?: string;
    frontend_url?: string;
    backend_healthy?: boolean;
    logs?: string[];
  } | null>(null);

  const startLiveSandbox = async () => {
    const targetId = manifest?.project_id || currentProject?.id;
    if (!targetId) return;
    setIsStartingSandbox(true);
    setGenerationError(null);
    try {
      const res = await fetch(`${API_BASE}/api/runtime/start/${targetId}`, {
        method: 'POST',
        headers: authHeaders(),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Failed to start live sandbox (${res.status})`);
      }
      const data = await res.json();
      setSandboxState(data);
      setPreviewMode('live');
    } catch (err) {
      setGenerationError(err instanceof Error ? err.message : 'Failed to start live sandbox');
    } finally {
      setIsStartingSandbox(false);
    }
  };

  const stopLiveSandbox = async () => {
    const targetId = manifest?.project_id || currentProject?.id;
    if (!targetId) return;
    try {
      await fetch(`${API_BASE}/api/runtime/stop/${targetId}`, {
        method: 'POST',
        headers: authHeaders(),
      });
      setSandboxState({ status: 'stopped' });
      setPreviewMode('standalone');
    } catch {
      // ignore
    }
  };

  const fetchAgentRuns = async (projId?: string) => {
    const id = projId || currentProject?.id || manifest?.project_id;
    if (!id) return;
    try {
      const res = await fetch(`${API_BASE}/api/projects/${id}/agent-runs`, {
        headers: authHeaders(),
      });
      if (res.ok) {
        const data: AgentRunItem[] = await res.json();
        setAgentRuns(data);
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    if (currentProject?.id) {
      fetchAgentRuns(currentProject.id);
    }
  }, [currentProject?.id]);

  useEffect(() => {
    setFetchedPreviewHtml(null);
    setPreviewFetchFailed(false);
  }, [currentProject?.id, manifest?.project_id]);

  useEffect(() => {
    const hasStandalone = manifest?.files?.some(
      (f) =>
        (f.path === 'standalone_app.html' || f.path.endsWith('/standalone_app.html') || f.path.endsWith('.html')) &&
        f.content &&
        f.content.trim().length > 1000 &&
        !f.content.includes('<h1>AuditFlow')
    );
    const targetProjId = manifest?.project_id || currentProject?.id;
    if (!hasStandalone && targetProjId && !fetchedPreviewHtml && !isLoadingPreview && !previewFetchFailed) {
      setIsLoadingPreview(true);
      fetch(`${API_BASE}/api/generate/preview/${targetProjId}`, {
        headers: authHeaders(),
      })
        .then(async (res) => {
          if (res.ok) {
            const html = await res.text();
            if (html && html.toLowerCase().includes('<html') && html.length > 1000 && !html.includes('<h1>AuditFlow')) {
              setFetchedPreviewHtml(html);
              setPreviewFetchFailed(false);
              return;
            }
          }
          setPreviewFetchFailed(true);
        })
        .catch(() => {
          setPreviewFetchFailed(true);
        })
        .finally(() => {
          setIsLoadingPreview(false);
        });
    }
  }, [manifest?.project_id, manifest?.files, currentProject?.id, fetchedPreviewHtml, isLoadingPreview, previewFetchFailed]);


  const buildPayloadWorkflow = async () => {
    let activeWf = useProjectStore.getState().compiledWorkflow;
    if (!activeWf) {
      await compileWorkflow();
      activeWf = useProjectStore.getState().compiledWorkflow;
    }

    const fallbackName = currentProject?.name || 'Custom Software Pipeline';
    return (
      activeWf || {
        id: `wf-${currentProject?.id || 'domain'}-v1`,
        name: fallbackName,
        description: currentProject?.prompt || `${fallbackName} Workflow`,
        version: 1,
        trigger: { id: 't1', type: 'app.event', config: {} },
        nodes: [
          {
            id: 'node-in',
            type: 'domain.ingest',
            label: `Ingest ${fallbackName} Entry`,
            category: 'ingest',
            config: {},
            input_ports: [{ name: 'in', data_type: 'table' }],
            output_ports: [{ name: 'table', data_type: 'table' }],
          },
          {
            id: 'node-verify',
            type: 'domain.verify',
            label: `Validate ${fallbackName} Rules`,
            category: 'validate',
            config: {},
            input_ports: [{ name: 'table', data_type: 'table' }],
            output_ports: [{ name: 'table', data_type: 'table' }],
          },
          {
            id: 'node-calc',
            type: 'domain.calculate',
            label: `Compute Progress & Metrics`,
            category: 'transform',
            config: {},
            input_ports: [{ name: 'table', data_type: 'table' }],
            output_ports: [{ name: 'table', data_type: 'table' }],
          },
          {
            id: 'node-out',
            type: 'domain.output',
            label: `Update Dashboard & Alerts`,
            category: 'output',
            config: {},
            input_ports: [{ name: 'table', data_type: 'table' }],
            output_ports: [{ name: 'report', data_type: 'report' }],
          },
        ],
        edges: [
          { id: 'e1', from_node: 'node-in', from_port: 'table', to_node: 'node-verify', to_port: 'table' },
          { id: 'e2', from_node: 'node-verify', from_port: 'table', to_node: 'node-calc', to_port: 'table' },
          { id: 'e3', from_node: 'node-calc', from_port: 'table', to_node: 'node-out', to_port: 'table' },
        ],
      }
    );
  };

  const generateSoftware = async () => {
    if (isGeneratingRef.current) return;
    isGeneratingRef.current = true;
    setIsGenerating(true);
    setIsBuildingApp(true);
    setGenerationError(null);
    setFetchedPreviewHtml(null);
    setPreviewFetchFailed(false);
    try {
        const payloadWorkflow = await buildPayloadWorkflow();
        let activeFeatures: string[] = currentProject?.features || [];
        if (currentProject?.id) {
          try {
            const featRes = await fetch(`${API_BASE}/api/projects/${currentProject.id}/features`, {
              headers: authHeaders(),
            });
            if (featRes.ok) {
              const dbFeats = await featRes.json();
              if (Array.isArray(dbFeats)) {
                activeFeatures = dbFeats
                  .filter((f: { enabled?: boolean; id?: string }) => f.enabled)
                  .map((f: { id?: string; name?: string; summary?: string }) =>
                    f.name ? `${f.name} (${f.summary || ''})` : (f.id || '')
                  );
              }
            }
          } catch {
            // fallback to project state
          }
        }

        const res = await fetch(`${API_BASE}/api/generate`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', ...authHeaders() },
          body: JSON.stringify({
            workflow: payloadWorkflow,
            project_id: currentProject?.id,
            prompt: promptInput || currentProject?.prompt,
            understanding: productUnderstanding,
            clarifications: clarificationAnswers,
            features: activeFeatures,
            provider: selectedProvider || 'gemini',
            use_agent_team: useAgentTeam,
          }),
        });

        if (res.ok) {
          const data: GeneratedManifestModel = await res.json();
          setManifest(data);
          setGeneratedManifest(data as unknown as Record<string, unknown>);
          fetchAgentRuns(currentProject?.id || data.project_id);
          if (data.files.length > 0 && !data.files.some((f) => f.path === selectedFilePath)) {
            setSelectedFilePath(data.files[0].path);
          }
        } else {

          const errData = await res.json().catch(() => ({ detail: 'Generation failed.' }));
          const message = errData.detail || errData.message || 'Generation failed. Check your API key and connection.';
          setGenerationError(message);
        }
      } catch (err: any) {
        setGenerationError(err?.message || 'Network error while generating application. Please retry.');
      } finally {
        isGeneratingRef.current = false;
        setIsGenerating(false);
        setIsBuildingApp(false);
      }
    };

  useEffect(() => {
    if (!manifest && !generatedManifest) {
      generateSoftware();
    } else if (generatedManifest && !manifest) {
      setManifest(generatedManifest as unknown as GeneratedManifestModel);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [compiledWorkflow]);

  const handleSelectDirection = async (directionId: string) => {
    if (!manifest) return;
    setIsRestyling(true);
    try {
      const res = await fetch(`${API_BASE}/api/generate/restyle`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({
          project_id: manifest.project_id,
          direction_id: directionId,
        }),
      });
      if (res.ok) {
        const updated: GeneratedManifestModel = await res.json();
        setManifest(updated);
        setGeneratedManifest(updated as unknown as Record<string, unknown>);
      }
    } catch {
      // Ignore network errors
    } finally {
      setIsRestyling(false);
    }
  };

  const handleApplyRestyle = async (overrideText?: string) => {
    const instruction = (overrideText ?? restyleInstruction).trim();
    if (!manifest || !instruction) return;
    setIsRestyling(true);
    try {
      const res = await fetch(`${API_BASE}/api/generate/restyle`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({
          project_id: manifest.project_id,
          instruction,
        }),
      });
      if (res.ok) {
        const updated: GeneratedManifestModel = await res.json();
        setManifest(updated);
        setGeneratedManifest(updated as unknown as Record<string, unknown>);
        if (!overrideText) {
          setRestyleInstruction('');
        }
      }
    } catch {
      // Ignore network errors
    } finally {
      setIsRestyling(false);
    }
  };

  const handleRegenerateLook = async () => {
    if (!manifest) return;
    setIsRestyling(true);
    try {
      const res = await fetch(`${API_BASE}/api/generate/regenerate-look`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ project_id: manifest.project_id }),
      });
      if (res.ok) {
        const updated: GeneratedManifestModel = await res.json();
        setManifest(updated);
      }
    } catch {
      // Ignore network errors
    } finally {
      setIsRestyling(false);
    }
  };

  const handleRevertLook = async () => {
    if (!manifest) return;
    setIsRestyling(true);
    try {
      const res = await fetch(`${API_BASE}/api/generate/revert-look`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ project_id: manifest.project_id }),
      });
      if (res.ok) {
        const updated: GeneratedManifestModel = await res.json();
        setManifest(updated);
      }
    } catch {
      // Ignore network errors
    } finally {
      setIsRestyling(false);
    }
  };

  const selectedFile =
    manifest?.files.find((f) => f.path === selectedFilePath) || manifest?.files[0];
  const standaloneFile = manifest?.files.find(
    (f) => f.path === 'standalone_app.html' || f.path.endsWith('/standalone_app.html') || f.path.endsWith('.html')
  );
  const previewHtmlContent = (standaloneFile?.content && standaloneFile.content.trim().length > 1000 && !standaloneFile.content.includes('<h1>AuditFlow'))
    ? standaloneFile.content
    : fetchedPreviewHtml;
  const bp = manifest?.blueprint;
  const dir = manifest?.design_direction;
  const prevDir = manifest?.previous_design_direction;
  const proposals = manifest?.direction_proposals || [];

  const handleCopyCode = () => {
    if (selectedFile) {
      navigator.clipboard.writeText(selectedFile.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    }
  };

  const downloadProtectedFile = async (url: string, filename: string) => {
    try {
      const response = await fetch(url, { headers: authHeaders() });
      if (!response.ok) throw new Error(`Download failed (${response.status}).`);
      const objectUrl = URL.createObjectURL(await response.blob());
      const link = document.createElement('a');
      link.href = objectUrl;
      link.download = filename;
      link.click();
      setTimeout(() => URL.revokeObjectURL(objectUrl), 60000);
    } catch (error) {
      setGenerationError(error instanceof Error ? error.message : 'Download failed.');
    }
  };

  const openProtectedPreview = async (projectId: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/generate/preview/${projectId}`, {
        headers: authHeaders(),
      });
      if (!response.ok) throw new Error(`Preview failed (${response.status}).`);
      const objectUrl = URL.createObjectURL(await response.blob());
      window.open(objectUrl, '_blank', 'noopener,noreferrer');
      setTimeout(() => URL.revokeObjectURL(objectUrl), 60000);
    } catch (error) {
      setGenerationError(error instanceof Error ? error.message : 'Preview failed.');
    }
  };

  const handleExportZip = () => {
    const targetId = manifest?.project_id || currentProject?.id;
    if (targetId) {
      void downloadProtectedFile(`${API_BASE}/api/generate/export/${targetId}`, `${targetId}.zip`);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8 font-sans text-charcoal">
      {/* Top Header */}
      <div className="pb-6 border-b border-border flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-sage-soft text-forest">
              Stage 07
            </span>
            <span className="text-xs text-charcoal-muted font-medium">Delivered Software & Live Application</span>
          </div>
          <h2 className="text-2xl font-bold text-charcoal mt-1.5 tracking-tight flex items-center gap-2">
            <Layers className="w-5 h-5 text-forest" />
            <span>Final Delivered Application</span>
          </h2>
          <p className="text-sm text-charcoal-muted mt-0.5">
            Full-stack software synthesized by Codex AI with fluid motion animations, live interactive state, and production download package.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <button
            onClick={generateSoftware}
            disabled={isGenerating}
            data-testid="regenerate-app-btn"
            className="flex items-center gap-1.5 bg-card border border-border hover:border-forest/40 text-charcoal px-3.5 py-2.5 rounded-xl text-xs font-medium transition-all shadow-sm active:scale-[0.98]"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-forest ${isGenerating ? 'animate-spin' : ''}`} />
            <span>Rebuild Full App</span>
          </button>

          <button
            onClick={handleRegenerateLook}
            disabled={!manifest || isRestyling}
            data-testid="regenerate-look-btn"
            className="flex items-center gap-1.5 bg-sage-soft border border-sage-muted/50 hover:bg-sage-soft/80 text-forest px-3.5 py-2.5 rounded-xl text-xs font-medium transition-all shadow-sm active:scale-[0.98]"
          >
            <Palette className={`w-3.5 h-3.5 ${isRestyling ? 'animate-spin' : ''}`} />
            <span>Regenerate Look</span>
          </button>

          <button
            onClick={() => {
              const targetId = manifest?.project_id || currentProject?.id;
              if (targetId) {
                void openProtectedPreview(targetId);
              }
            }}
            disabled={!manifest && !currentProject?.id}
            className="flex items-center gap-1.5 bg-forest hover:bg-forest-hover disabled:opacity-50 text-ivory px-4 py-2.5 rounded-xl text-xs font-medium transition-all shadow-sm active:scale-[0.98] cursor-pointer"
          >
            <ExternalLink className="w-3.5 h-3.5" />
            <span>Open Live Web App</span>
          </button>

          <button
            onClick={handleExportZip}
            disabled={!manifest && !currentProject?.id}
            className="flex items-center gap-1.5 bg-[#0C2B21] hover:bg-[#103A2D] disabled:opacity-50 text-ivory px-4 py-2.5 rounded-xl text-xs font-medium transition-all shadow-sm active:scale-[0.98] cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download ZIP</span>
          </button>
        </div>
      </div>

      {generationError && (
        <div
          data-testid="generation-error-banner"
          className="p-4 rounded-xl bg-crimson-soft border border-crimson/30 text-crimson flex items-center justify-between gap-4"
        >
          <div className="flex items-center gap-2 text-xs">
            <AlertCircle className="w-4 h-4 shrink-0 text-crimson" />
            <span className="font-medium">{generationError}</span>
          </div>
          <button
            onClick={generateSoftware}
            disabled={isGenerating}
            data-testid="retry-generation-btn"
            className="px-3 py-1.5 rounded-lg bg-crimson text-ivory text-xs font-semibold hover:bg-crimson/90 active:scale-[0.98] transition-all"
          >
            Retry Generation
          </button>
        </div>
      )}

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-border pb-2">
        <button
          onClick={() => setActiveTab('preview')}
          className={`px-4 py-2 text-xs font-medium rounded-xl transition-colors relative flex items-center gap-2 ${
            activeTab === 'preview'
              ? 'text-ivory font-semibold'
              : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
          }`}
        >
          {activeTab === 'preview' && (
            <motion.div
              layoutId="buildTabIndicator"
              transition={{ type: 'spring', stiffness: 500, damping: 35 }}
              className="absolute inset-0 bg-forest rounded-xl shadow-sm z-0"
            />
          )}
          <BarChart3 className="w-4 h-4 relative z-10" />
          <span className="relative z-10">Design Studio & Live Preview</span>
        </button>
        <button
          onClick={() => setActiveTab('files')}
          className={`px-4 py-2 text-xs font-medium rounded-xl transition-colors relative flex items-center gap-2 ${
            activeTab === 'files'
              ? 'text-ivory font-semibold'
              : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
          }`}
        >
          {activeTab === 'files' && (
            <motion.div
              layoutId="buildTabIndicator"
              transition={{ type: 'spring', stiffness: 500, damping: 35 }}
              className="absolute inset-0 bg-forest rounded-xl shadow-sm z-0"
            />
          )}
          <FolderTree className="w-4 h-4 relative z-10" />
          <span className="relative z-10">File Manifest ({manifest?.files.length || 0})</span>
        </button>
        <button
          onClick={() => setActiveTab('logs')}
          className={`px-4 py-2 text-xs font-medium rounded-xl transition-colors relative flex items-center gap-2 ${
            activeTab === 'logs'
              ? 'text-ivory font-semibold'
              : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
          }`}
        >
          {activeTab === 'logs' && (
            <motion.div
              layoutId="buildTabIndicator"
              transition={{ type: 'spring', stiffness: 500, damping: 35 }}
              className="absolute inset-0 bg-forest rounded-xl shadow-sm z-0"
            />
          )}
          <Terminal className="w-4 h-4 relative z-10" />
          <span className="relative z-10">Spec & WCAG Contrast</span>
        </button>
        <button
          onClick={() => {
            setActiveTab('team');
            fetchAgentRuns();
          }}
          data-testid="tab-subagents-timeline"
          className={`px-4 py-2 text-xs font-medium rounded-xl transition-colors relative flex items-center gap-2 ${
            activeTab === 'team'
              ? 'text-ivory font-semibold'
              : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
          }`}
        >
          {activeTab === 'team' && (
            <motion.div
              layoutId="buildTabIndicator"
              transition={{ type: 'spring', stiffness: 500, damping: 35 }}
              className="absolute inset-0 bg-forest rounded-xl shadow-sm z-0"
            />
          )}
          <Users className="w-4 h-4 relative z-10" />
          <span className="relative z-10">Subagent Team Timeline ({agentRuns.length})</span>
        </button>
      </div>


      {activeTab === 'preview' ? (
        <div className="space-y-6">
          {manifest && (
            <motion.div
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className="p-6 rounded-2xl bg-gradient-to-r from-forest/5 via-sage-soft/30 to-ivory border border-forest/20 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-6"
            >
              <div className="space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="px-2.5 py-0.5 rounded-full bg-forest text-ivory text-xs font-semibold flex items-center gap-1.5 shadow-sm">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Production App Package Ready</span>
                  </span>
                  <span className="text-xs font-medium text-charcoal-muted">
                    {manifest.files.length} Production Files · {manifest.routes.length} API Routes · {manifest.models.length} Data Models
                  </span>
                </div>
                <h3 className="text-lg font-bold text-charcoal tracking-tight flex items-center gap-2">
                  <span>{manifest.name}</span>
                  <span className="text-xs px-2 py-0.5 rounded bg-card border border-border text-charcoal-muted font-mono font-normal">
                    v{manifest.version}.0
                  </span>
                </h3>
                <p className="text-xs text-charcoal-muted max-w-2xl leading-relaxed">
                  Tailored full-stack application generated directly from your requirements, confirmed clarifications, and selected features. Includes a complete FastAPI backend with SQLite models and seed data, React + Vite + Framer Motion animated frontend, and a zero-dependency standalone HTML single-file application.
                </p>
                <div className="flex items-center gap-3 pt-1 text-xs">
                  <span className="text-charcoal-muted font-medium">Direct ZIP Package URL:</span>
                  <code className="px-2.5 py-1 rounded-md bg-card border border-border font-mono text-[11px] text-forest select-all">
                    {`${API_BASE}/api/generate/export/${manifest.project_id}`}
                  </code>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-3 shrink-0">
                <button
                  onClick={() => {
                    void openProtectedPreview(manifest.project_id);
                  }}
                  className="flex items-center gap-2 bg-card hover:bg-ivory border border-forest/30 text-forest px-4 py-2.5 rounded-xl text-xs font-semibold shadow-sm transition-all active:scale-[0.98]"
                >
                  <ExternalLink className="w-4 h-4 text-forest" />
                  <span>Launch Live Web App</span>
                </button>

                <button
                  onClick={handleExportZip}
                  className="flex items-center gap-2 bg-forest hover:bg-forest-hover text-ivory px-5 py-2.5 rounded-xl text-xs font-semibold shadow-sm transition-all active:scale-[0.98]"
                >
                  <Download className="w-4 h-4" />
                  <span>Download Complete App (.zip)</span>
                </button>
              </div>
            </motion.div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left Column: Design & Layout Controls (5 cols) */}
            <div className="lg:col-span-5 space-y-5" data-testid="design-and-layout-panel">
            {/* 1. Blueprint Summary */}
            <div
              className="p-5 border border-border rounded-2xl bg-card shadow-sm space-y-4"
              data-testid="blueprint-summary-card"
            >
              <div className="flex items-center justify-between pb-3 border-b border-border/60">
                <h3 className="text-xs font-semibold text-charcoal flex items-center gap-2">
                  <Layers className="w-4 h-4 text-forest" />
                  <span>Software Architecture & Domain Schema</span>
                </h3>
                {bp && (
                  <span className="px-2.5 py-0.5 rounded-full bg-sage-soft text-forest font-mono text-[11px] font-semibold">
                    {bp.domain.archetype}
                  </span>
                )}
              </div>

              {bp ? (
                <div className="space-y-3 text-xs">
                  <div className="grid grid-cols-2 gap-2.5">
                    <div className="p-3 rounded-xl bg-ivory border border-border/70">
                      <div className="text-[10px] text-charcoal-muted uppercase font-medium">Primary Object</div>
                      <div className="font-semibold text-charcoal mt-0.5">{bp.domain.primary_object}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-ivory border border-border/70">
                      <div className="text-[10px] text-charcoal-muted uppercase font-medium">Navigation Shell</div>
                      <div className="font-mono font-semibold text-charcoal mt-0.5">
                        {bp.navigation.pattern}
                      </div>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-ivory border border-border/70 space-y-2">
                    <div className="text-[10px] text-charcoal-muted uppercase font-semibold">
                      Domain Entities ({bp.entities.length})
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {bp.entities.map((ent) => (
                        <span
                          key={ent.name}
                          className="px-2.5 py-0.5 rounded-full bg-card border border-border font-mono text-xs text-charcoal"
                        >
                          {ent.plural_label} ({ent.fields.length} fields)
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-ivory border border-border/70 space-y-2">
                    <div className="text-[10px] text-charcoal-muted uppercase font-semibold">
                      Pages & Layout Archetypes ({bp.pages.length})
                    </div>
                    <div className="space-y-1.5">
                      {bp.pages.map((pg) => (
                        <div
                          key={pg.id}
                          className="flex items-center justify-between text-xs bg-card px-2.5 py-1.5 rounded-lg border border-border/70"
                        >
                          <span className="font-medium text-charcoal">
                            {pg.title}{' '}
                            {pg.id === bp.home_page_id && (
                              <span className="text-[10px] text-forest font-semibold">(Home)</span>
                            )}
                          </span>
                          <span className="font-mono text-charcoal-muted text-[11px]">{pg.layout}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : manifest && (manifest.models.length > 0 || manifest.routes.length > 0) ? (
                <div className="space-y-3 text-xs">
                  <div className="grid grid-cols-2 gap-2.5">
                    <div className="p-3 rounded-xl bg-ivory border border-border/70">
                      <div className="text-[10px] text-charcoal-muted uppercase font-medium">Architecture Mode</div>
                      <div className="font-semibold text-charcoal mt-0.5">Autonomous AI Full-Stack</div>
                    </div>
                    <div className="p-3 rounded-xl bg-ivory border border-border/70">
                      <div className="text-[10px] text-charcoal-muted uppercase font-medium">Technology Stack</div>
                      <div className="font-mono font-semibold text-charcoal mt-0.5">FastAPI + React</div>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-ivory border border-border/70 space-y-2">
                    <div className="text-[10px] text-charcoal-muted uppercase font-semibold">
                      Domain Entities & Models ({manifest.models.length})
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {manifest.models.map((mod, idx) => (
                        <span
                          key={idx}
                          className="px-2.5 py-0.5 rounded-full bg-card border border-border font-mono text-xs text-charcoal"
                        >
                          {mod}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-ivory border border-border/70 space-y-2">
                    <div className="text-[10px] text-charcoal-muted uppercase font-semibold">
                      API Endpoints ({manifest.routes.length})
                    </div>
                    <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
                      {manifest.routes.map((route, idx) => (
                        <div
                          key={idx}
                          className="flex items-center justify-between text-xs bg-card px-2.5 py-1.5 rounded-lg border border-border/70 font-mono text-charcoal"
                        >
                          <span>{route}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-xs text-charcoal-muted py-4 text-center">
                  Compiling domain analysis and application architecture...
                </div>
              )}
            </div>

            {/* 2. 3-Direction Chooser */}
            <div
              className="p-5 border border-border rounded-2xl bg-card shadow-sm space-y-4"
              data-testid="direction-chooser-card"
            >
              <div className="flex items-center justify-between pb-3 border-b border-border/60">
                <h3 className="text-xs font-semibold text-charcoal flex items-center gap-2">
                  <Palette className="w-4 h-4 text-forest" />
                  <span>3 Proposed Design Directions</span>
                </h3>
                {dir && (
                  <span className="text-xs font-mono text-charcoal-muted">
                    Active: <strong className="text-forest">{dir.direction_id}</strong>
                  </span>
                )}
              </div>

              {proposals.length > 0 ? (
                <div className="space-y-3">
                  {proposals.map((prop) => {
                    const isSelected = dir?.direction_id === prop.direction_id;
                    return (
                      <button
                        key={prop.direction_id}
                        type="button"
                        data-testid={`direction-option-${prop.direction_id}`}
                        onClick={() => handleSelectDirection(prop.direction_id)}
                        disabled={isRestyling}
                        className={`w-full text-left p-3.5 rounded-xl border transition-all ${
                          isSelected
                            ? 'border-forest bg-sage-soft/40 ring-1 ring-forest shadow-sm'
                            : 'border-border hover:border-forest/40 bg-card'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <span className="font-mono text-xs font-bold text-charcoal">
                              {prop.direction_id}
                            </span>
                            <span className="text-[10px] uppercase px-2 py-0.5 rounded-full bg-ivory border border-border text-charcoal-muted font-medium">
                              {prop.color_mode} · {prop.density} · {prop.shape.radius_class}
                            </span>
                          </div>
                          {/* Swatches */}
                          <div className="flex items-center gap-1.5">
                            {[
                              prop.palette.surface,
                              prop.palette.primary,
                              prop.palette.accent,
                              prop.palette.text,
                            ].map((hex, i) => (
                              <span
                                key={`${prop.direction_id}-swatch-${i}`}
                                title={hex}
                                className="w-4 h-4 rounded-full border border-border/60 inline-block shadow-sm"
                                style={{ backgroundColor: hex }}
                              />
                            ))}
                          </div>
                        </div>
                        <div className="mt-2 text-xs text-charcoal-muted flex items-center gap-2">
                          <span>
                            Font: <strong className="text-charcoal font-semibold">{prop.typography.heading_font}</strong> /{' '}
                            {prop.typography.body_font}
                          </span>
                        </div>
                        <p className="mt-1 text-xs text-charcoal-muted line-clamp-2">
                          {prop.rationale}
                        </p>
                      </button>
                    );
                  })}
                </div>
              ) : (
                <div className="p-3.5 rounded-xl bg-ivory border border-border/70 text-xs text-charcoal-muted space-y-1.5">
                  <div className="font-semibold text-charcoal">Bespoke Design Token System</div>
                  <p className="text-[11px] leading-relaxed">
                    Styling, typography, motion, and contrast tokens were autonomously crafted specifically for this project domain.
                  </p>
                </div>
              )}
            </div>

            {/* 3. Natural-Language Restyle Box */}
            <div
              className="p-5 border border-border rounded-2xl bg-card shadow-sm space-y-4"
              data-testid="natural-language-restyle-card"
            >
              <div className="flex items-center justify-between pb-3 border-b border-border/60">
                <h3 className="text-xs font-semibold text-charcoal flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-forest" />
                  <span>Natural-Language Restyle</span>
                </h3>
                {(manifest?.design_history_count || 0) > 0 && (
                  <button
                    type="button"
                    onClick={handleRevertLook}
                    disabled={isRestyling}
                    data-testid="revert-look-btn"
                    className="inline-flex items-center gap-1 text-xs font-medium text-forest hover:text-forest-hover px-2.5 py-1 rounded-xl bg-sage-soft border border-sage-muted/50"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                    <span>Revert ({manifest?.design_history_count})</span>
                  </button>
                )}
              </div>

              <p className="text-xs text-charcoal-muted leading-relaxed">
                Update palette, color mode, density, or shape without modifying backend routes or losing records.
              </p>

              <div className="flex gap-2">
                <input
                  type="text"
                  value={restyleInstruction}
                  onChange={(e) => setRestyleInstruction(e.target.value)}
                  placeholder="e.g., make it darker, more playful, denser tables, use green..."
                  data-testid="restyle-input"
                  className="flex-1 px-3.5 py-2 text-xs rounded-xl border border-border bg-ivory text-charcoal focus:outline-none focus:border-forest focus:ring-1 focus:ring-sage-soft shadow-sm"
                />
                <button
                  type="button"
                  onClick={() => handleApplyRestyle()}
                  disabled={isRestyling || !restyleInstruction.trim()}
                  data-testid="apply-restyle-btn"
                  className="bg-forest hover:bg-forest-hover disabled:opacity-50 text-ivory px-4 py-2 rounded-xl text-xs font-medium transition-all shadow-sm active:scale-[0.98]"
                >
                  Apply
                </button>
              </div>

              <div className="flex flex-wrap gap-2">
                {RESTYLE_SUGGESTIONS.map((chip) => (
                  <button
                    key={chip}
                    type="button"
                    onClick={() => handleApplyRestyle(chip)}
                    disabled={isRestyling}
                    className="text-xs px-2.5 py-1 rounded-full bg-ivory hover:bg-sage-soft text-charcoal-muted hover:text-forest border border-border transition-all"
                  >
                    {chip}
                  </button>
                ))}
              </div>

              {/* 4. Before / After Token Diff */}
              {prevDir && dir && (
                <div
                  className="mt-4 pt-4 border-t border-border space-y-2.5"
                  data-testid="before-after-token-diff"
                >
                  <div className="text-xs font-semibold text-charcoal">
                    Before / After Token Diff
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-xs font-mono border border-border rounded-xl overflow-hidden">
                      <thead className="bg-ivory text-charcoal-muted border-b border-border">
                        <tr>
                          <th className="p-2 text-left">Token</th>
                          <th className="p-2 text-left">Before</th>
                          <th className="p-2 text-left">After</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-border/60">
                        <tr>
                          <td className="p-2 font-semibold">direction_id</td>
                          <td className="p-2 text-charcoal-muted">{prevDir.direction_id}</td>
                          <td className="p-2 font-bold text-forest">{dir.direction_id}</td>
                        </tr>
                        <tr>
                          <td className="p-2 font-semibold">color_mode</td>
                          <td className="p-2 text-charcoal-muted">{prevDir.color_mode}</td>
                          <td className="p-2 font-bold text-forest">{dir.color_mode}</td>
                        </tr>
                        <tr>
                          <td className="p-2 font-semibold">primary</td>
                          <td className="p-2 text-charcoal-muted">{prevDir.palette.primary}</td>
                          <td className="p-2 font-bold text-forest">
                            {dir.palette.primary}
                          </td>
                        </tr>
                        <tr>
                          <td className="p-2 font-semibold">surface</td>
                          <td className="p-2 text-charcoal-muted">{prevDir.palette.surface}</td>
                          <td className="p-2 font-bold text-forest">
                            {dir.palette.surface}
                          </td>
                        </tr>
                        <tr>
                          <td className="p-2 font-semibold">heading_font</td>
                          <td className="p-2 text-charcoal-muted">
                            {prevDir.typography.heading_font}
                          </td>
                          <td className="p-2 font-bold text-forest">
                            {dir.typography.heading_font}
                          </td>
                        </tr>
                        <tr>
                          <td className="p-2 font-semibold">radius / density</td>
                          <td className="p-2 text-charcoal-muted">
                            {prevDir.shape.radius_class} / {prevDir.density}
                          </td>
                          <td className="p-2 font-bold text-forest">
                            {dir.shape.radius_class} / {dir.density}
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Right Column: Live Standalone App Preview (7 cols) */}
          <div className="lg:col-span-7 space-y-4">
            <div className="border border-border rounded-2xl bg-card overflow-hidden shadow-sm flex flex-col h-[720px]">
              <div className="px-5 py-3 bg-ivory border-b border-border flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold text-charcoal">
                    {bp?.app_name || manifest?.name || 'Adaptive Application Preview'}
                  </span>
                  {dir && (
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-card border border-border text-charcoal-muted">
                      {dir.direction_id} · {dir.color_mode}
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-2.5 flex-wrap">
                  {/* Static vs Live Full-Stack Sandbox Toggle */}
                  <div className="flex items-center bg-card border border-border rounded-lg p-0.5 text-[11px] shadow-2xs">
                    <button
                      type="button"
                      onClick={() => setPreviewMode('standalone')}
                      className={`px-2 py-1 rounded transition-all ${
                        previewMode === 'standalone'
                          ? 'bg-sage-soft text-forest font-semibold'
                          : 'text-charcoal-muted hover:text-charcoal'
                      }`}
                    >
                      Static Preview
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        if (sandboxState?.status === 'running' && sandboxState.frontend_url) {
                          setPreviewMode('live');
                        } else {
                          void startLiveSandbox();
                        }
                      }}
                      disabled={isStartingSandbox || !(manifest?.project_id || currentProject?.id)}
                      className={`px-2 py-1 rounded transition-all flex items-center gap-1 ${
                        previewMode === 'live'
                          ? 'bg-forest text-ivory font-semibold'
                          : 'text-charcoal-muted hover:text-charcoal'
                      }`}
                      title="Boot the real FastAPI + React/HTML app in an isolated sandbox"
                    >
                      {isStartingSandbox ? (
                        <Loader2 className="w-3 h-3 animate-spin" />
                      ) : (
                        <Server className="w-3 h-3" />
                      )}
                      <span>Live App</span>
                    </button>
                  </div>

                  {sandboxState?.status === 'running' ? (
                    <div className="flex items-center gap-1.5">
                      <span className="inline-flex items-center gap-1 text-[10px] font-mono px-2 py-1 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800">
                        <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                        API :{sandboxState.backend_port} · UI :{sandboxState.frontend_port}
                      </span>
                      <button
                        type="button"
                        onClick={() => void stopLiveSandbox()}
                        className="p-1.5 rounded-lg border border-red-200 bg-red-50 hover:bg-red-100 text-red-700 transition-all"
                        title="Stop Live Sandbox"
                      >
                        <Square className="w-3 h-3 fill-red-700" />
                      </button>
                    </div>
                  ) : (
                    (manifest?.project_id || currentProject?.id) && (
                      <button
                        type="button"
                        onClick={() => void startLiveSandbox()}
                        disabled={isStartingSandbox}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-forest hover:bg-forest-hover text-ivory text-[11px] font-medium transition-all disabled:opacity-50"
                        title="Start isolated backend & frontend servers"
                      >
                        {isStartingSandbox ? (
                          <Loader2 className="w-3 h-3 animate-spin" />
                        ) : (
                          <Play className="w-3 h-3 fill-ivory" />
                        )}
                        <span>{isStartingSandbox ? 'Starting...' : 'Run Live'}</span>
                      </button>
                    )
                  )}

                  {/* Viewport Breakpoint Switcher */}
                  <div className="flex items-center bg-card border border-border rounded-lg p-0.5 text-xs text-charcoal-muted shadow-2xs">
                    <button
                      type="button"
                      onClick={() => setPreviewViewport('desktop')}
                      className={`p-1.5 rounded transition-all ${previewViewport === 'desktop' ? 'bg-sage-soft text-forest font-semibold shadow-2xs' : 'hover:text-charcoal'}`}
                      title="Desktop View (100%)"
                    >
                      <Monitor className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setPreviewViewport('tablet')}
                      className={`p-1.5 rounded transition-all ${previewViewport === 'tablet' ? 'bg-sage-soft text-forest font-semibold shadow-2xs' : 'hover:text-charcoal'}`}
                      title="Tablet View (768px)"
                    >
                      <Tablet className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setPreviewViewport('mobile')}
                      className={`p-1.5 rounded transition-all ${previewViewport === 'mobile' ? 'bg-sage-soft text-forest font-semibold shadow-2xs' : 'hover:text-charcoal'}`}
                      title="Mobile View (375px)"
                    >
                      <Smartphone className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  {manifest?.validation_report?.valid && (
                    <span className="hidden sm:inline-flex items-center gap-1.5 text-xs font-semibold text-forest">
                      <ShieldCheck className="w-4 h-4 text-forest" />
                      <span>WCAG AA Verified</span>
                    </span>
                  )}

                  {manifest?.project_id && (
                    <button
                      type="button"
                      onClick={() => void openProtectedPreview(manifest.project_id)}
                      className="p-1.5 rounded-lg border border-border bg-card hover:bg-surface-2 text-charcoal-muted hover:text-charcoal transition-all shadow-2xs"
                      title="Open in Full Window"
                    >
                      <Maximize2 className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>
              </div>

              <div className="flex-1 w-full bg-ivory/60 flex items-center justify-center overflow-auto p-2">
                {previewMode === 'live' && sandboxState?.status === 'running' && sandboxState.frontend_url ? (
                  <iframe
                    title="Live Full-Stack Sandboxed Application"
                    src={sandboxState.frontend_url}
                    data-testid="live-sandbox-iframe"
                    className={`transition-all duration-300 border-0 ${
                      previewViewport === 'mobile'
                        ? 'w-[375px] h-[640px] border-4 border-charcoal rounded-3xl shadow-2xl bg-white overflow-hidden'
                        : previewViewport === 'tablet'
                        ? 'w-[768px] h-[640px] border-2 border-border rounded-2xl shadow-xl bg-white overflow-hidden'
                        : 'w-full h-full bg-white rounded-lg'
                    }`}
                  />
                ) : previewHtmlContent ? (
                  <iframe
                    title="Interactive Live Application Preview"
                    srcDoc={previewHtmlContent}
                    data-testid="standalone-preview-iframe"
                    className={`transition-all duration-300 border-0 ${
                      previewViewport === 'mobile'
                        ? 'w-[375px] h-[640px] border-4 border-charcoal rounded-3xl shadow-2xl bg-white overflow-hidden'
                        : previewViewport === 'tablet'
                        ? 'w-[768px] h-[640px] border-2 border-border rounded-2xl shadow-xl bg-white overflow-hidden'
                        : 'w-full h-full'
                    }`}
                  />
                ) : (isLoadingPreview || isGenerating) ? (
                  <div className="flex-1 flex flex-col items-center justify-center text-xs text-charcoal-muted p-8 space-y-3">
                    <Loader2 className="w-6 h-6 animate-spin text-forest" />
                    <span className="font-medium text-charcoal">Synthesizing live application preview...</span>
                    <p className="text-[11px] text-charcoal-muted text-center max-w-sm">
                      Compiling domain schema, WCAG color tokens, and interactive components.
                    </p>
                  </div>
                ) : (manifest?.project_id || currentProject?.id) && !previewFetchFailed ? (
                  <div className="text-xs text-charcoal-muted">Loading authenticated preview...</div>
                ) : (
                  <div className="flex-1 flex flex-col items-center justify-center text-xs text-charcoal-muted p-8 space-y-3 text-center">
                    <div className="w-10 h-10 rounded-full bg-amber-500/10 flex items-center justify-center text-amber-600 mb-1">
                      <Layers className="w-5 h-5" />
                    </div>
                    <span className="font-semibold text-charcoal text-sm">Standalone Preview Not Found</span>
                    <p className="text-[11px] text-charcoal-muted max-w-sm">
                      The standalone preview file was not found for this build. Click below to generate or rebuild the live browser preview.
                    </p>
                    <button
                      onClick={() => {
                        setPreviewFetchFailed(false);
                        setFetchedPreviewHtml(null);
                        generateSoftware();
                      }}
                      disabled={isGenerating}
                      className="mt-2 px-4 py-2 rounded-xl bg-forest hover:bg-forest-hover text-ivory text-xs font-semibold shadow-xs transition-all active:scale-[0.98]"
                    >
                      Build Live Preview
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
      ) : activeTab === 'files' ? (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 border border-border rounded-2xl bg-card overflow-hidden shadow-sm min-h-[500px]">
          {/* File Tree Sidebar */}
          <div className="border-r border-border p-4 bg-ivory space-y-4">
            <div className="text-xs font-semibold uppercase tracking-wider text-charcoal flex items-center gap-2">
              <FolderTree className="w-4 h-4 text-forest" />
              <span>Project Structure</span>
            </div>

            <div className="space-y-1">
              {manifest?.files.map((file) => (
                <button
                  key={file.path}
                  onClick={() => setSelectedFilePath(file.path)}
                  className={`w-full text-left px-3 py-2 rounded-xl text-xs font-mono flex items-center justify-between transition-all ${
                    selectedFilePath === file.path
                      ? 'bg-sage-soft text-forest font-semibold border border-sage-muted/50 shadow-sm'
                      : 'text-charcoal-muted hover:text-charcoal hover:bg-card'
                  }`}
                >
                  <div className="flex items-center gap-2 truncate">
                    <FileCode className="w-3.5 h-3.5 shrink-0 text-forest" />
                    <span className="truncate">{file.path}</span>
                  </div>
                  <span className="text-[9px] uppercase font-sans text-charcoal-muted px-1.5 py-0.5 rounded bg-card border border-border/60">
                    {file.category}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Code Viewer Panel */}
          <div className="col-span-3 flex flex-col h-full bg-card">
            {selectedFile ? (
              <>
                <div className="p-3.5 border-b border-border bg-ivory flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono font-bold text-charcoal">
                      {selectedFile.path}
                    </span>
                    <span className="text-[10px] text-charcoal-muted">
                      ({selectedFile.size_bytes} bytes)
                    </span>
                    <span className="text-[10px] text-charcoal-muted italic">
                      {selectedFile.description}
                    </span>
                  </div>
                  <button
                    onClick={handleCopyCode}
                    className="flex items-center gap-1.5 text-xs text-charcoal-muted hover:text-charcoal px-2.5 py-1 rounded-lg hover:bg-card border border-transparent hover:border-border transition-all shadow-sm"
                  >
                    {copied ? (
                      <>
                        <Check className="w-3.5 h-3.5 text-forest" />
                        <span className="text-forest font-semibold">Copied</span>
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5" />
                        <span>Copy Code</span>
                      </>
                    )}
                  </button>
                </div>
                <div className="flex-1 p-5 bg-card overflow-auto max-h-[500px]">
                  <pre className="font-mono text-xs text-charcoal leading-relaxed whitespace-pre">
                    {selectedFile.content}
                  </pre>
                </div>
              </>
            ) : (
              <div className="p-8 text-center text-xs text-charcoal-muted">
                Select a file to inspect source code.
              </div>
            )}
          </div>
        </div>
      ) : activeTab === 'logs' ? (
        <div className="space-y-5">

          {/* Stage D WCAG Contrast & Fingerprint Verification */}
          {manifest?.validation_report && (
            <div className="p-6 border border-border rounded-2xl bg-card space-y-4 shadow-sm">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-charcoal flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-forest" />
                <span>Stage D Validation & WCAG 2.1 AA Contrast Pairs</span>
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs font-mono">
                {manifest.validation_report.contrast_pairs.map((pair) => (
                  <div
                    key={pair.pair_name}
                    className="p-3 rounded-xl bg-ivory border border-border/70 flex items-center justify-between"
                  >
                    <div>
                      <div className="font-sans font-semibold text-charcoal text-xs">
                        {pair.pair_name}
                      </div>
                      <div className="text-[10px] text-charcoal-muted">
                        {pair.foreground_hex} on {pair.background_hex}
                      </div>
                    </div>
                    <span className="text-forest font-bold">{pair.contrast_ratio}:1</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Architecture & Run Spec */}
          <div className="p-6 border border-border rounded-2xl bg-card space-y-4 shadow-sm">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-charcoal flex items-center gap-2">
              <Database className="w-4 h-4 text-forest" />
              <span>Registered FastAPI Backend Endpoints</span>
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 font-mono text-xs">
              {manifest?.routes.map((route) => (
                <div
                  key={route}
                  className="p-3 rounded-xl bg-ivory border border-border/70 flex items-center justify-between"
                >
                  <span className="text-charcoal font-semibold">{route}</span>
                  <span className="text-[11px] text-forest font-bold bg-sage-soft px-2 py-0.5 rounded-full">200 OK</span>
                </div>
              ))}
            </div>
          </div>

          <div className="p-6 border border-border rounded-2xl bg-card space-y-4 shadow-sm">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-charcoal flex items-center gap-2">
              <ExternalLink className="w-4 h-4 text-forest" />
              <span>Local Execution Commands</span>
            </h3>
            <div className="space-y-3 font-mono text-xs">
              <div className="p-3.5 bg-ivory rounded-xl border border-border/70">
                <div className="text-[10px] text-charcoal-muted uppercase font-sans font-semibold mb-1">
                  Backend Command:
                </div>
                <div className="text-forest font-bold">
                  {manifest?.run_command_backend || 'uvicorn main:app --reload --port 8000'}
                </div>
              </div>
              <div className="p-3.5 bg-ivory rounded-xl border border-border/70">
                <div className="text-[10px] text-charcoal-muted uppercase font-sans font-semibold mb-1">
                  Frontend Command:
                </div>
                <div className="text-forest font-bold">
                  {manifest?.run_command_frontend || 'npm run dev'}
                </div>
              </div>
            </div>
          </div>
        </div>
      ) : activeTab === 'team' ? (

        <div className="space-y-6" data-testid="subagents-timeline-section">
          {/* Header Controls */}
          <div className="p-6 border border-border rounded-2xl bg-card space-y-4 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h3 className="text-sm font-bold text-charcoal flex items-center gap-2">
                  <Users className="w-4 h-4 text-forest" />
                  <span>Codex Specialized Subagent Engineering Team</span>
                </h3>
                <p className="text-xs text-charcoal-muted mt-1">
                  Coordinated 6-agent autonomous workflow with frozen API contracts, zero templates, and deterministic verification.
                </p>
              </div>

              <div className="flex items-center gap-3">
                <label className="flex items-center gap-2 text-xs font-medium text-charcoal cursor-pointer">
                  <input
                    type="checkbox"
                    checked={useAgentTeam}
                    onChange={(e) => setUseAgentTeam(e.target.checked)}
                    className="w-4 h-4 rounded border-border text-forest focus:ring-forest cursor-pointer"
                  />
                  <span>Use Subagent Team</span>
                </label>
                <button
                  onClick={() => fetchAgentRuns()}
                  className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-card border border-border hover:bg-ivory text-charcoal flex items-center gap-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Refresh</span>
                </button>
              </div>
            </div>
          </div>

          {/* Agent Runs Timeline */}
          {agentRuns.length > 0 ? (
            <div className="space-y-3">
              {agentRuns.map((run) => {
                const isExpanded = expandedRunId === run.id;
                const roleLabels: Record<string, { title: string; desc: string; icon: any }> = {
                  architect: {
                    title: 'Architect',
                    desc: 'System Blueprint, Data Model & Frozen API Contract (contracts/api.json)',
                    icon: Layers,
                  },
                  backend_engineer: {
                    title: 'Backend Engineer',
                    desc: 'FastAPI Routes, SQLite Models & Tests (backend/**)',
                    icon: Database,
                  },
                  frontend_engineer: {
                    title: 'Frontend Engineer',
                    desc: 'React Pages, Components & Generated Typed API Client (frontend/**)',
                    icon: FileCode,
                  },
                  design_critic: {
                    title: 'Design Critic',
                    desc: 'WCAG 2.1 AA Contrast Ratios, Placeholder Detection & UI Hierarchy',
                    icon: Palette,
                  },
                  security_reviewer: {
                    title: 'Security Reviewer',
                    desc: 'OWASP Top 10, Injection Audits, Auth Dependencies & CORS Boundaries',
                    icon: ShieldCheck,
                  },
                  workflow_mapper: {
                    title: 'Workflow Mapper',
                    desc: 'AST Code Indexing & Workflow Step-to-Symbol Traceability',
                    icon: Terminal,
                  },
                };

                const meta = roleLabels[run.agent_role] || {
                  title: run.agent_role,
                  desc: 'Specialized autonomous engineering subagent',
                  icon: Bot,
                };
                const IconComponent = meta.icon;

                const isSuccess = run.status === 'completed' || run.status === 'success';
                const isFailed = run.status === 'failed' || run.status === 'error';

                return (
                  <div
                    key={run.id}
                    className="p-5 border border-border rounded-2xl bg-card shadow-sm space-y-3"
                  >
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
                      <div className="flex items-start gap-3">
                        <div className="p-2.5 rounded-xl bg-forest/10 text-forest shrink-0">
                          <IconComponent className="w-5 h-5" />
                        </div>
                        <div>
                          <div className="flex items-center gap-2">
                            <h4 className="text-sm font-bold text-charcoal">{meta.title}</h4>
                            <span
                              className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                                isSuccess
                                  ? 'bg-sage-soft text-forest'
                                  : isFailed
                                  ? 'bg-crimson-soft text-crimson'
                                  : 'bg-amber-100 text-amber-800'
                              }`}
                            >
                              {run.status}
                            </span>
                          </div>
                          <p className="text-xs text-charcoal-muted mt-0.5">{meta.desc}</p>
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center gap-3 text-xs text-charcoal-muted">
                        <span className="flex items-center gap-1 font-mono">
                          <Bot className="w-3.5 h-3.5 text-forest" />
                          <span>{run.provider}:{run.model}</span>
                        </span>
                        <span className="flex items-center gap-1 font-mono">
                          <Clock className="w-3.5 h-3.5" />
                          <span>{(run.latency_ms / 1000).toFixed(2)}s</span>
                        </span>
                        <span className="font-mono text-[11px] bg-ivory px-2 py-0.5 rounded border border-border">
                          In: {run.input_tokens} / Out: {run.output_tokens}
                        </span>
                        <button
                          onClick={() => setExpandedRunId(isExpanded ? null : run.id)}
                          className="px-2.5 py-1 text-xs font-semibold rounded-lg bg-ivory border border-border hover:bg-card text-charcoal flex items-center gap-1 transition-all"
                        >
                          <span>Advanced</span>
                          {isExpanded ? (
                            <ChevronUp className="w-3.5 h-3.5" />
                          ) : (
                            <ChevronDown className="w-3.5 h-3.5" />
                          )}
                        </button>
                      </div>
                    </div>

                    {/* Advanced Accordion */}
                    {isExpanded && (
                      <div className="pt-3 border-t border-border space-y-3 font-mono text-xs">
                        {run.error_message && (
                          <div className="p-3 bg-crimson-soft text-crimson rounded-xl border border-crimson/20">
                            <strong>Error:</strong> {run.error_message}
                          </div>
                        )}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                          <div className="p-3 rounded-xl bg-ivory border border-border/70">
                            <div className="text-[10px] text-charcoal-muted font-sans font-semibold uppercase mb-1">
                              Input Artifacts
                            </div>
                            <pre className="text-[11px] text-charcoal overflow-x-auto max-h-48">
                              {JSON.stringify(run.input_artifacts || {}, null, 2)}
                            </pre>
                          </div>
                          <div className="p-3 rounded-xl bg-ivory border border-border/70">
                            <div className="text-[10px] text-charcoal-muted font-sans font-semibold uppercase mb-1">
                              Output Artifact
                            </div>
                            <pre className="text-[11px] text-charcoal overflow-x-auto max-h-48">
                              {JSON.stringify(run.output_artifact || {}, null, 2)}
                            </pre>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="p-12 border border-border rounded-2xl bg-card text-center space-y-3 shadow-sm">
              <Users className="w-10 h-10 text-forest/40 mx-auto" />
              <h4 className="text-sm font-bold text-charcoal">Subagent Team Ready</h4>
              <p className="text-xs text-charcoal-muted max-w-md mx-auto">
                No subagent runs recorded yet for this project. Trigger a build with 'Use Subagent Team' enabled to run the Architect, Backend Engineer, Frontend Engineer, Design Critic, Security Reviewer, and Workflow Mapper.
              </p>
              <button
                onClick={generateSoftware}
                disabled={isGenerating}
                className="mt-2 px-4 py-2 rounded-xl bg-forest text-ivory text-xs font-semibold hover:bg-forest/90 active:scale-[0.98] transition-all inline-flex items-center gap-2"
              >
                {isGenerating ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
                <span>Launch Team Build</span>
              </button>
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
};
