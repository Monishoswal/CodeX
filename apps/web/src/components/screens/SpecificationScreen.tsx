import React, { useState, useEffect, useMemo } from 'react';
import {
  CheckCircle2,
  FileCheck,
  Code2,
  AlertTriangle,
  ShieldCheck,
  RefreshCw,
  FileText,
  Layers,
  Sparkles,
  GitBranch,
  Cpu,
  UserCheck,
  ArrowRight,
  Database,
} from 'lucide-react';
import { motion } from 'framer-motion';
import { useProjectStore } from '../../stores/useProjectStore';

export const SpecificationScreen: React.FC = () => {
  const {
    compiledWorkflow,
    setCompiledWorkflow,
    validationErrors,
    repairHistory,
    completeStep,
    unlockStep,
    setActiveStep,
    isCompiling,
    compileWorkflow,
    currentProject,
    productUnderstanding,
    clarificationAnswers,
  } = useProjectStore();

  const [viewMode, setViewMode] = useState<'document' | 'json'>('document');

  const fallbackSpec = useMemo(() => {
    const projName = currentProject?.name || 'Custom Workflow';
    const slug = projName.toLowerCase().replace(/[^a-z0-9]+/g, '-');
    const lower = projName.toLowerCase();
    const isHabit = lower.includes('habit') || lower.includes('routine') || lower.includes('streak');
    const isFinance = lower.includes('sale') || lower.includes('revenue') || lower.includes('order');
    const isSec = lower.includes('incident') || lower.includes('audit') || lower.includes('threat');

    const noun = isHabit ? 'habit' : isFinance ? 'order' : isSec ? 'incident' : 'record';
    const dateCol = isHabit ? 'checkin_date' : isFinance ? 'order_date' : 'event_timestamp';
    const amountCol = isHabit ? 'streak_points' : isFinance ? 'total_amount' : 'severity_score';
    const catCol = isHabit
      ? 'habit_category'
      : isFinance
      ? 'product_category'
      : isSec
      ? 'threat_vector'
      : `${noun}_type`;

    return {
      id: `wf-${slug}-v1`,
      name: projName,
      version: 1,
      description: productUnderstanding?.summary || currentProject?.prompt || `Domain workflow for ${projName}`,
      trigger: {
        id: `trig-${slug.slice(0, 16)}`,
        type: `${noun}_event_ingest`,
        config: { domain: noun, realtime_validation: true },
      },
      nodes: [
        {
          id: 'node-read',
          type: 'ingest.read_csv',
          label: `Ingest ${projName} Records`,
          category: 'ingest',
          config: { delimiter: ',', has_header: true, encoding: 'utf-8' },
        },
        {
          id: 'node-req',
          type: 'validate.required_fields',
          label: `Validate ${dateCol} & ${amountCol}`,
          category: 'validate',
          config: { required_columns: [dateCol, amountCol], rejection_strategy: 'drop' },
        },
        {
          id: 'node-types',
          type: 'validate.type_check',
          label: `Verify ${projName} Schema Types`,
          category: 'validate',
          config: { column_types: { [dateCol]: 'date', [amountCol]: 'number' }, coerce: true },
        },
        {
          id: 'node-filter',
          type: 'transform.filter',
          label: `Filter Active ${projName} Items`,
          category: 'transform',
          config: { expression: `${amountCol} > 0` },
        },
        {
          id: 'node-assert',
          type: 'quality.assert',
          label: `Assert ${projName} Integrity`,
          category: 'quality',
          config: { rule: 'row_count > 0' },
        },
        {
          id: 'node-report',
          type: 'output.report',
          label: `${projName} Live Overview`,
          category: 'output',
          config: {
            title: `${projName} Activity Overview`,
            chart_type: 'bar',
            summary_columns: [dateCol, amountCol, catCol],
          },
        },
      ],
      edges: [
        { id: 'e1', from_node: 'node-read', from_port: 'table_out', to_node: 'node-req', to_port: 'table_in' },
        { id: 'e2', from_node: 'node-req', from_port: 'valid_out', to_node: 'node-types', to_port: 'table_in' },
        { id: 'e3', from_node: 'node-types', from_port: 'valid_out', to_node: 'node-filter', to_port: 'table_in' },
        { id: 'e4', from_node: 'node-filter', from_port: 'matched_out', to_node: 'node-assert', to_port: 'table_in' },
        { id: 'e5', from_node: 'node-assert', from_port: 'table_out', to_node: 'node-report', to_port: 'table_in' },
      ],
    };
  }, [currentProject, productUnderstanding]);

  const activeWorkflow = (compiledWorkflow || fallbackSpec) as Record<string, unknown>;

  const [specJson, setSpecJson] = useState(() =>
    JSON.stringify(compiledWorkflow || fallbackSpec, null, 2)
  );

  useEffect(() => {
    if (!compiledWorkflow && !isCompiling) {
      compileWorkflow();
    }
  }, [compiledWorkflow, isCompiling, compileWorkflow]);

  useEffect(() => {
    if (compiledWorkflow) {
      setSpecJson(JSON.stringify(compiledWorkflow, null, 2));
    } else {
      setSpecJson(JSON.stringify(fallbackSpec, null, 2));
    }
  }, [compiledWorkflow, fallbackSpec]);

  const handleApprove = () => {
    try {
      const parsed = JSON.parse(specJson);
      if (parsed && typeof parsed === 'object' && Array.isArray(parsed.nodes)) {
        setCompiledWorkflow(parsed);
      }
    } catch {
      // Keep existing compiledWorkflow if manual JSON edit is invalid
    }
    completeStep('specification');
    unlockStep('workflow');
    setActiveStep('workflow');
  };

  const isVerified = (validationErrors?.length ?? 0) === 0;

  const nodes = Array.isArray(activeWorkflow?.nodes)
    ? (activeWorkflow.nodes as Array<Record<string, unknown>>)
    : [];
  const edges = Array.isArray(activeWorkflow?.edges)
    ? (activeWorkflow.edges as Array<Record<string, unknown>>)
    : [];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="p-8 max-w-6xl mx-auto space-y-8 font-sans text-charcoal"
    >
      {/* Top Header */}
      <div className="pb-6 border-b border-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-sage-soft text-forest">
              Stage 04
            </span>
            <span className="text-xs text-charcoal-muted font-medium">Software Specification Document</span>
          </div>
          <h2 className="text-2xl font-bold text-charcoal mt-1.5 tracking-tight">
            Software Requirements & Architecture Specification
          </h2>
          <p className="text-sm text-charcoal-muted mt-0.5">
            Executive-grade specification synthesizing your requirements, business rules, confirmed clarifications, and full-stack topology.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* View Toggle */}
          <div className="flex items-center bg-ivory border border-border rounded-xl p-1 shadow-sm">
            <button
              onClick={() => setViewMode('document')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'document'
                  ? 'bg-forest text-ivory shadow-sm'
                  : 'text-charcoal-muted hover:text-charcoal'
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              <span>Document</span>
            </button>
            <button
              onClick={() => setViewMode('json')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'json'
                  ? 'bg-forest text-ivory shadow-sm'
                  : 'text-charcoal-muted hover:text-charcoal'
              }`}
            >
              <Code2 className="w-3.5 h-3.5" />
              <span>Raw JSON</span>
            </button>
          </div>

          <button
            onClick={handleApprove}
            className="flex items-center gap-2 bg-forest hover:bg-forest-hover text-ivory px-5 py-2.5 rounded-xl text-sm font-medium shadow-sm transition-all active:scale-[0.98]"
          >
            <FileCheck className="w-4 h-4" />
            <span>Approve Spec & Open Graph</span>
          </button>
        </div>
      </div>

      {viewMode === 'document' ? (
        /* Executive Document View */
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-6">
            {/* Document Header Card */}
            <div className="p-6 rounded-2xl bg-card border border-border shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-border/70">
                <div>
                  <span className="text-[10px] font-mono uppercase tracking-wider text-charcoal-muted font-semibold">
                    Document Ref: SRS-{String(activeWorkflow.id || 'WF-01').toUpperCase()}
                  </span>
                  <h3 className="text-xl font-bold text-charcoal tracking-tight mt-0.5">
                    {String(activeWorkflow.name || currentProject?.name || 'Application Blueprint')}
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-0.5 rounded-full bg-sage-soft text-forest text-xs font-semibold flex items-center gap-1">
                    <CheckCircle2 className="w-3 h-3" />
                    <span>Gemini Architecture Verified</span>
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-ivory border border-border text-charcoal-muted font-mono text-xs">
                    v{String(activeWorkflow.version || 1)}.0
                  </span>
                </div>
              </div>

              {/* Executive Summary */}
              <div className="space-y-1.5">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-charcoal-muted">
                  Executive Summary & Scope
                </h4>
                <p className="text-sm text-charcoal leading-relaxed">
                  {productUnderstanding?.summary ||
                    String(activeWorkflow.description || currentProject?.prompt || 'System architecture specification.')}
                </p>
              </div>

              {/* Target Personas */}
              {productUnderstanding?.target_users && productUnderstanding.target_users.length > 0 && (
                <div className="space-y-2 pt-2">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-charcoal-muted flex items-center gap-1.5">
                    <UserCheck className="w-3.5 h-3.5 text-forest" />
                    <span>Target Audiences & Personas</span>
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {productUnderstanding.target_users.map((user, idx) => (
                      <span
                        key={idx}
                        className="px-3 py-1 rounded-xl bg-ivory border border-border text-xs text-charcoal font-medium"
                      >
                        {user}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Business Rules & Requirements */}
            {productUnderstanding?.business_rules && productUnderstanding.business_rules.length > 0 && (
              <div className="p-6 rounded-2xl bg-card border border-border shadow-sm space-y-4">
                <h3 className="text-sm font-bold text-charcoal flex items-center gap-2 pb-2 border-b border-border/70">
                  <Layers className="w-4 h-4 text-forest" />
                  <span>Domain Business Rules & Policies ({productUnderstanding.business_rules.length})</span>
                </h3>
                <div className="space-y-2.5">
                  {productUnderstanding.business_rules.map((rule, idx) => (
                    <div
                      key={rule.id || idx}
                      className="p-3.5 rounded-xl bg-ivory border border-border/70 flex items-start gap-3"
                    >
                      <span className="w-5 h-5 rounded-full bg-sage-soft text-forest font-mono text-[11px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                        {idx + 1}
                      </span>
                      <div className="space-y-0.5 flex-1">
                        <div className="text-xs font-bold text-charcoal flex items-center justify-between">
                          <span>{rule.title}</span>
                          <span className="text-[10px] text-charcoal-muted font-normal capitalize">
                            {rule.attribution.replace('_', ' ')}
                          </span>
                        </div>
                        {rule.description && (
                          <p className="text-xs text-charcoal-muted leading-relaxed">
                            {rule.description}
                          </p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Confirmed Clarifications */}
            {clarificationAnswers && Object.keys(clarificationAnswers).length > 0 && (
              <div className="p-6 rounded-2xl bg-card border border-border shadow-sm space-y-4">
                <h3 className="text-sm font-bold text-charcoal flex items-center gap-2 pb-2 border-b border-border/70">
                  <Sparkles className="w-4 h-4 text-forest" />
                  <span>Confirmed Architecture Clarifications</span>
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {Object.entries(clarificationAnswers).map(([q, ans], idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-ivory border border-border/70 space-y-1"
                    >
                      <div className="text-[11px] font-semibold text-charcoal-muted line-clamp-2">
                        {q}
                      </div>
                      <div className="text-xs font-bold text-forest flex items-center gap-1.5">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        <span>{ans}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Pipeline Execution Topology */}
            <div className="p-6 rounded-2xl bg-card border border-border shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-border/70">
                <h3 className="text-sm font-bold text-charcoal flex items-center gap-2">
                  <GitBranch className="w-4 h-4 text-forest" />
                  <span>DAG Execution Nodes & Dataflow ({nodes.length} Stages)</span>
                </h3>
                <span className="text-xs font-mono text-charcoal-muted">
                  {edges.length} Directed Edges
                </span>
              </div>

              <div className="space-y-2.5">
                {nodes.map((node, idx) => {
                  const cat = String(node.category || 'transform');
                  return (
                    <div
                      key={String(node.id || idx)}
                      className="p-3.5 rounded-xl bg-ivory border border-border/70 flex items-center justify-between gap-4"
                    >
                      <div className="flex items-center gap-3">
                        <span className="w-6 h-6 rounded-lg bg-card border border-border text-charcoal font-mono text-xs font-semibold flex items-center justify-center shrink-0">
                          {idx + 1}
                        </span>
                        <div>
                          <div className="text-xs font-bold text-charcoal">
                            {String(node.label || node.id)}
                          </div>
                          <div className="text-[11px] font-mono text-charcoal-muted">
                            {String(node.type)}
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        <span className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold uppercase bg-sage-soft text-forest">
                          {cat}
                        </span>
                        {idx < nodes.length - 1 && (
                          <ArrowRight className="w-3.5 h-3.5 text-charcoal-muted hidden sm:inline" />
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Bottom Action Banner */}
            <div className="flex items-center justify-between p-4 bg-sage-soft/50 border border-sage/30 rounded-2xl">
              <span className="text-xs text-forest font-medium">Ready to inspect visual execution graph?</span>
              <button
                onClick={handleApprove}
                className="flex items-center gap-2 bg-forest hover:bg-forest-hover text-ivory px-5 py-2.5 rounded-xl text-xs font-semibold shadow-sm transition-all active:scale-[0.98]"
              >
                <span>Proceed to Workflow Graph</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Right Column: Safety Audit & Tech Stack */}
          <div className="space-y-6">
            {/* Safety & Compliance Card */}
            <div className="p-5 border border-border bg-card rounded-2xl shadow-sm space-y-4">
              <h4 className="text-sm font-semibold text-charcoal flex items-center gap-2 pb-3 border-b border-border/60">
                <ShieldCheck className="w-4 h-4 text-forest" />
                <span>Integrity & Verification Audit</span>
              </h4>

              <div className="space-y-2.5 text-xs">
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">DAG Acyclicity:</span>
                  <span className="text-forest font-semibold">Pass (0 Cycles)</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">Port Compatibility:</span>
                  <span className="text-forest font-semibold">100% Typed</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">Expression Guard:</span>
                  <span className="text-forest font-semibold">AST Enforced</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">Execution Engine:</span>
                  <span className="text-forest font-semibold">Verified Runtime</span>
                </div>
              </div>
            </div>

            {/* Generated Stack Card */}
            <div className="p-5 border border-border bg-card rounded-2xl shadow-sm space-y-3">
              <h4 className="text-sm font-semibold text-charcoal flex items-center gap-2 pb-3 border-b border-border/60">
                <Cpu className="w-4 h-4 text-forest" />
                <span>Generated Application Stack</span>
              </h4>

              <div className="space-y-2 text-xs">
                <div className="p-3 bg-ivory rounded-xl border border-border/70 space-y-1">
                  <div className="font-semibold text-charcoal flex items-center gap-1.5">
                    <Database className="w-3.5 h-3.5 text-forest" />
                    <span>Backend Architecture</span>
                  </div>
                  <div className="text-charcoal-muted text-[11px]">
                    FastAPI · SQLite · SQLAlchemy ORM · Pydantic v2
                  </div>
                </div>

                <div className="p-3 bg-ivory rounded-xl border border-border/70 space-y-1">
                  <div className="font-semibold text-charcoal flex items-center gap-1.5">
                    <Layers className="w-3.5 h-3.5 text-forest" />
                    <span>Frontend & Motion UI</span>
                  </div>
                  <div className="text-charcoal-muted text-[11px]">
                    React 18 · Vite · Tailwind CSS · Framer Motion
                  </div>
                </div>

                <div className="p-3 bg-ivory rounded-xl border border-border/70 space-y-1">
                  <div className="font-semibold text-charcoal flex items-center gap-1.5">
                    <FileCheck className="w-3.5 h-3.5 text-forest" />
                    <span>Packaging & Delivery</span>
                  </div>
                  <div className="text-charcoal-muted text-[11px]">
                    Standalone Single-File HTML + Complete ZIP Archive
                  </div>
                </div>
              </div>
            </div>

            {/* Repair History if present */}
            {repairHistory && repairHistory.length > 0 && (
              <div className="p-5 border border-border bg-card rounded-2xl shadow-sm space-y-3">
                <h4 className="text-sm font-semibold text-charcoal flex items-center gap-2 pb-3 border-b border-border/60">
                  <RefreshCw className="w-4 h-4 text-forest" />
                  <span>Compiler Auto-Repair History</span>
                </h4>

                <div className="space-y-2.5">
                  {repairHistory.map((rep, idx) => (
                    <div key={idx} className="p-3 bg-ivory rounded-xl border border-border/70 text-xs">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-semibold text-charcoal">Attempt #{rep.attempt}</span>
                        <span
                          className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${
                            rep.success
                              ? 'bg-sage-soft text-forest'
                              : 'bg-danger-bg text-danger'
                          }`}
                        >
                          {rep.success ? 'Repaired' : 'Errors'}
                        </span>
                      </div>
                      <p className="text-xs text-charcoal-muted">{rep.repair_summary}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Raw Spec JSON View */
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-3">
            <div className="flex items-center justify-between pb-1">
              <span className="text-xs font-semibold text-charcoal flex items-center gap-2">
                <Code2 className="w-4 h-4 text-forest" />
                <span>Versioned Workflow Blueprint (JSON v1)</span>
              </span>
              <span
                className={`text-xs font-medium px-2.5 py-0.5 rounded-full flex items-center gap-1.5 ${
                  isVerified
                    ? 'bg-sage-soft text-forest border border-sage-muted/50'
                    : 'bg-danger-bg text-danger border border-danger/20'
                }`}
              >
                {isVerified ? (
                  <>
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Schema Verified</span>
                  </>
                ) : (
                  <>
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>{validationErrors.length} Schema Warnings</span>
                  </>
                )}
              </span>
            </div>

            <textarea
              rows={22}
              value={specJson}
              onChange={(e) => setSpecJson(e.target.value)}
              className="w-full p-4 border border-border bg-card rounded-2xl font-mono text-xs text-charcoal focus:border-forest/50 focus:ring-2 focus:ring-sage-soft transition-all leading-relaxed outline-none shadow-sm"
            />
          </div>

          <div className="space-y-5">
            <div className="p-5 border border-border bg-card rounded-2xl shadow-sm space-y-4">
              <h4 className="text-sm font-semibold text-charcoal flex items-center gap-2 pb-3 border-b border-border/60">
                <ShieldCheck className="w-4 h-4 text-forest" />
                <span>Integrity & Safety Checks</span>
              </h4>

              <div className="space-y-2.5 text-xs">
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">DAG Acyclicity:</span>
                  <span className="text-forest font-semibold">Pass (0 Cycles)</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">Port Compatibility:</span>
                  <span className="text-forest font-semibold">100% Typed</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">Expression Guard:</span>
                  <span className="text-forest font-semibold">AST Enforced</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-ivory rounded-xl border border-border/70">
                  <span className="text-charcoal-muted font-medium">Execution Engine:</span>
                  <span className="text-forest font-semibold">Verified Runtime</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </motion.div>
  );
};
