import React, { useState, useEffect } from 'react';
import {
  CheckCircle2,
  XCircle,
  Play,
  ArrowRight,
  ShieldAlert,
  Loader2,
  ChevronDown,
  ChevronUp,
  FileCode,
  Check,
  AlertTriangle,
  Wrench,
} from 'lucide-react';
import { useProjectStore } from '../../stores/useProjectStore';
import { TestCaseModel, TestResultModel } from '../../types';
import { motion, AnimatePresence } from 'framer-motion';

export const TestsScreen: React.FC = () => {
  const {
    generatedTests,
    testResults,
    isTesting,
    isFixingTests,
    fixSuccessMessage,
    fixFailingTests,
    testSuiteSummary,
    fetchOrGenerateTests,
    executeTestSuite,
    setActiveStep,
    unlockStep,
    completeStep,
  } = useProjectStore();

  const [activeFilter, setActiveFilter] = useState<'all' | 'happy_path' | 'edge_case'>('all');
  const [expandedTestId, setExpandedTestId] = useState<string | null>(null);

  useEffect(() => {
    if (generatedTests.length === 0) {
      fetchOrGenerateTests();
    }
  }, [generatedTests.length, fetchOrGenerateTests]);

  const handleRunAll = async () => {
    const passed = await executeTestSuite();
    if (passed) {
      completeStep('tests');
      unlockStep('build');
    }
  };

  const handleNext = () => {
    completeStep('tests');
    unlockStep('build');
    setActiveStep('build');
  };

  const resultMap = new Map<string, TestResultModel>();
  testResults.forEach((r) => resultMap.set(r.test_case_id, r));

  const filteredTests = generatedTests.filter((t) => {
    if (activeFilter === 'all') return true;
    return t.category === activeFilter;
  });

  const totalCount = generatedTests.length;
  const passedCount = testResults.filter((r) => r.passed).length;
  const failedCount = testResults.filter((r) => !r.passed).length;
  const hasRun = testResults.length > 0;
  const happyCount = generatedTests.filter((t) => t.category === 'happy_path').length;
  const edgeCount = generatedTests.filter((t) => t.category !== 'happy_path').length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="p-8 max-w-6xl mx-auto space-y-8 font-sans text-charcoal"
    >
      {/* Header */}
      <div className="pb-6 border-b border-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-sage-soft text-forest">
              Stage 06
            </span>
            <span className="text-xs text-charcoal-muted font-medium">Automated Verification</span>
          </div>
          <h2 className="text-2xl font-bold text-charcoal mt-1.5 tracking-tight">
            Automated Test Matrix & Edge Cases
          </h2>
          <p className="text-sm text-charcoal-muted mt-0.5">
            Application-specific test matrix synthesized by Gemini and evaluated against independent execution oracles.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <motion.button
            onClick={handleRunAll}
            disabled={isTesting}
            whileHover={isTesting ? {} : { scale: 1.02 }}
            whileTap={isTesting ? {} : { scale: 0.98 }}
            className="flex items-center gap-2 bg-forest hover:bg-forest-hover disabled:opacity-40 text-ivory px-5 py-2.5 rounded-xl text-sm font-medium shadow-sm transition-all"
          >
            {isTesting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin text-ivory" />
                <span>Executing Test Run...</span>
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-ivory text-ivory" />
                <span>Run All Tests</span>
              </>
            )}
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleNext}
            className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium transition-all shadow-sm cursor-pointer ${
              hasRun && failedCount === 0
                ? 'bg-sage-soft hover:bg-sage-soft/80 text-forest border border-sage-muted/50'
                : 'bg-card border border-border hover:border-forest/40 text-charcoal'
            }`}
          >
            <span>Proceed to Built App</span>
            <ArrowRight className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Metrics Banner */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-4 bg-card border border-border rounded-2xl shadow-sm">
          <div className="text-xs text-charcoal-muted font-medium">Total Test Cases</div>
          <div className="text-2xl font-bold text-charcoal mt-1">{totalCount}</div>
        </div>

        <div className="p-4 bg-card border border-border rounded-2xl shadow-sm">
          <div className="text-xs text-charcoal-muted font-medium">Passed Checks</div>
          <div className="text-2xl font-bold text-forest mt-1">{passedCount}</div>
        </div>

        <div className="p-4 bg-card border border-border rounded-2xl shadow-sm">
          <div className="text-xs text-charcoal-muted font-medium">Edge Anomaly Catches</div>
          <div className="text-2xl font-bold text-charcoal mt-1">
            {hasRun ? testResults.filter((r) => r.passed && generatedTests.find((t) => t.id === r.test_case_id)?.category !== 'happy_path').length : edgeCount}
          </div>
        </div>

        <div className="p-4 bg-card border border-border rounded-2xl shadow-sm">
          <div className="text-xs text-charcoal-muted font-medium">Verification Oracle</div>
          <div className="text-sm font-semibold text-charcoal mt-2 flex items-center gap-1.5">
            <Check className="w-4 h-4 text-forest" />
            <span>Independent Python</span>
          </div>
        </div>
      </div>

      {/* Category Filter Tabs */}
      <div className="flex items-center justify-between pb-2 border-b border-border">
        <div className="flex items-center gap-2 text-xs">
          <button
            onClick={() => setActiveFilter('all')}
            className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
              activeFilter === 'all'
                ? 'bg-forest text-ivory shadow-sm'
                : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
            }`}
          >
            All ({totalCount})
          </button>
          <button
            onClick={() => setActiveFilter('happy_path')}
            className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
              activeFilter === 'happy_path'
                ? 'bg-forest text-ivory shadow-sm'
                : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
            }`}
          >
            Happy Path ({happyCount})
          </button>
          <button
            onClick={() => setActiveFilter('edge_case')}
            className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
              activeFilter === 'edge_case'
                ? 'bg-forest text-ivory shadow-sm'
                : 'bg-card border border-border text-charcoal-muted hover:text-charcoal'
            }`}
          >
            Edge & Domain Tests ({edgeCount})
          </button>
        </div>

        <div className="text-xs font-mono text-charcoal-muted">
          {hasRun && testSuiteSummary && (
            <span>Exec Time: {testSuiteSummary.results.reduce((acc, r) => acc + r.duration_ms, 0).toFixed(1)} ms</span>
          )}
        </div>
      </div>

      {/* Auto-Repair Failure Hero Banner */}
      {hasRun && failedCount > 0 && (
        <motion.div
          initial={{ opacity: 0, y: -6 }}
          animate={{ opacity: 1, y: 0 }}
          className="p-5 bg-[#FDF2F2] border border-[#E8A4A4] rounded-2xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-sm"
        >
          <div className="flex items-start gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-[#FCE8E8] border border-[#E8A4A4] flex items-center justify-center text-[#B84242] shrink-0 font-bold">
              <ShieldAlert className="w-5 h-5 text-[#B84242]" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h4 className="text-sm font-bold text-[#202A24]">
                  {failedCount} Test Check{failedCount > 1 ? 's' : ''} Failed Verification
                </h4>
                <span className="text-[10px] uppercase font-bold bg-[#B84242] text-white px-2 py-0.5 rounded-full">
                  Action Required
                </span>
              </div>
              <p className="text-xs text-[#68736B] mt-1 leading-relaxed max-w-2xl">
                Independent oracle validation caught boundary discrepancies in workflow logic. Click Auto-Fix to have the AI compiler diagnose the root cause, patch node ASTs, and verify all assertions.
              </p>
            </div>
          </div>

          <motion.button
            whileHover={isFixingTests ? {} : { scale: 1.02 }}
            whileTap={isFixingTests ? {} : { scale: 0.98 }}
            onClick={() => fixFailingTests()}
            disabled={isFixingTests}
            className="flex items-center gap-2 bg-[#B84242] hover:bg-[#A33838] disabled:opacity-50 text-white px-5 py-2.5 rounded-xl text-xs font-semibold shadow-sm transition-all shrink-0 cursor-pointer"
          >
            {isFixingTests ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin text-white" />
                <span>Auto-Repairing with AI...</span>
              </>
            ) : (
              <>
                <Wrench className="w-4 h-4 text-white" />
                <span>Auto-Fix All Issues with AI</span>
              </>
            )}
          </motion.button>
        </motion.div>
      )}

      {/* Auto-Repair Success Banner */}
      {fixSuccessMessage && (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          className="p-4 bg-[#E4E8DF] border border-[#CBD7CE] rounded-2xl flex items-center justify-between text-xs text-[#174C3C] shadow-sm"
        >
          <div className="flex items-center gap-2.5">
            <CheckCircle2 className="w-5 h-5 text-[#287A50] shrink-0" />
            <div>
              <span className="font-bold text-sm text-[#174C3C]">Auto-Repair Verified</span>
              <p className="text-xs text-[#28624E] mt-0.5">{fixSuccessMessage}</p>
            </div>
          </div>
          <span className="text-[11px] font-semibold bg-white text-[#174C3C] px-3 py-1 rounded-xl border border-[#CBD7CE] shadow-xs shrink-0">
            100% Passed
          </span>
        </motion.div>
      )}

      {/* Test Cases List */}
      <div className="space-y-3">
        {filteredTests.map((tc: TestCaseModel, idx: number) => {
          const res = resultMap.get(tc.id);
          const isExpanded = expandedTestId === tc.id;
          const status = res ? (res.passed ? 'passed' : 'failed') : 'pending';

          return (
            <div
              key={tc.id}
              className={`rounded-2xl border transition-all overflow-hidden shadow-sm ${
                status === 'failed'
                  ? 'border-danger/50 bg-card'
                  : status === 'passed'
                  ? 'border-border bg-card hover:border-forest/40'
                  : 'border-border bg-card'
              }`}
            >
              <div
                onClick={() => setExpandedTestId(isExpanded ? null : tc.id)}
                className="p-4 flex items-center justify-between cursor-pointer select-none"
              >
                <div className="flex items-center gap-3.5 min-w-0 pr-4">
                  {status === 'passed' ? (
                    <CheckCircle2 className="w-5 h-5 text-forest shrink-0" />
                  ) : status === 'failed' ? (
                    <XCircle className="w-5 h-5 text-danger shrink-0" />
                  ) : (
                    <div className="w-5 h-5 rounded-full border border-border shrink-0 flex items-center justify-center text-xs text-charcoal-muted">
                      •
                    </div>
                  )}

                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono text-sage font-medium">#{String(idx + 1).padStart(2, '0')}</span>
                      <span className="text-sm font-semibold text-charcoal truncate">{tc.name}</span>
                      <span
                        className={`text-[10px] capitalize px-2 py-0.5 rounded-full font-medium ${
                          tc.category === 'happy_path'
                            ? 'bg-sage-soft text-forest border border-sage-muted/40'
                            : 'bg-ivory text-charcoal-muted border border-border'
                        }`}
                      >
                        {tc.category.replace('_', ' ')}
                      </span>
                    </div>
                    <p className="text-xs text-charcoal-muted mt-0.5 truncate">{tc.description}</p>
                  </div>
                </div>

                <div className="flex items-center gap-3 shrink-0">
                  {status === 'failed' && (
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        fixFailingTests(tc.id);
                      }}
                      disabled={isFixingTests}
                      className="flex items-center gap-1.5 px-3 py-1 rounded-xl bg-[#FCE8E8] hover:bg-[#F9DADA] text-[#B84242] border border-[#E8A4A4] text-xs font-semibold transition-all shrink-0 cursor-pointer"
                    >
                      {isFixingTests ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <Wrench className="w-3.5 h-3.5" />
                      )}
                      <span>Fix This Test</span>
                    </button>
                  )}
                  {res && (
                    <span className="text-xs font-mono text-charcoal-muted">
                      {res.duration_ms} ms
                    </span>
                  )}
                  {isExpanded ? (
                    <ChevronUp className="w-4 h-4 text-charcoal-muted" />
                  ) : (
                    <ChevronDown className="w-4 h-4 text-charcoal-muted" />
                  )}
                </div>
              </div>

              {/* Expanded Inspection Accordion */}
              <AnimatePresence>
                {isExpanded && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    transition={{ duration: 0.18, ease: [0.2, 0, 0, 1] }}
                    className="overflow-hidden px-5 pb-5 pt-3 border-t border-border bg-ivory space-y-4 text-xs"
                  >
                    {/* Failure Diagnostic if failed */}
                    {res && !res.passed && (
                      <div className="p-4 bg-danger-bg border border-danger/30 rounded-xl space-y-2.5 text-danger">
                        <div className="flex items-center gap-1.5 font-semibold">
                          <ShieldAlert className="w-4 h-4 text-danger" />
                          <span>Failure Explanation</span>
                        </div>
                        <div className="text-xs text-danger leading-relaxed font-mono">
                          {res.explanation}
                        </div>
                        {res.failing_node && (
                          <div className="text-xs">
                            <strong>Failing Node:</strong>{' '}
                            <code className="bg-card px-1.5 py-0.5 rounded border border-danger/20">{res.failing_node}</code>
                          </div>
                        )}
                        {res.remediation && (
                          <div className="text-xs">
                            <strong>Remediation:</strong> {res.remediation}
                          </div>
                        )}
                        <div className="pt-2 border-t border-danger/20 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
                          <span className="text-[11px] text-danger/80">
                            Auto-repair will patch the failing node AST and align boundary rules.
                          </span>
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              fixFailingTests(tc.id);
                            }}
                            disabled={isFixingTests}
                            className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-[#B84242] hover:bg-[#A33838] text-white text-xs font-semibold transition-all shadow-xs cursor-pointer shrink-0"
                          >
                            {isFixingTests ? (
                              <Loader2 className="w-3.5 h-3.5 animate-spin text-white" />
                            ) : (
                              <Wrench className="w-3.5 h-3.5 text-white" />
                            )}
                            <span>Apply Auto-Fix</span>
                          </button>
                        </div>
                      </div>
                    )}

                    {/* Input Snapshot */}
                    <div>
                      <div className="font-semibold text-charcoal text-xs mb-1.5 flex items-center gap-1.5">
                        <FileCode className="w-3.5 h-3.5 text-forest" />
                        <span>Input Fixture (Synthetic Data)</span>
                      </div>
                      <pre className="p-3.5 bg-surface-2 border border-border rounded-xl font-mono text-xs text-charcoal overflow-x-auto max-h-36">
                        {String(tc.input_data.file || tc.input_data.file_in || '<Empty string>')}
                      </pre>
                    </div>

                    {/* Expected Criteria */}
                    <div className="grid grid-cols-2 gap-4 pt-1">
                      <div className="p-3 bg-card border border-border rounded-xl">
                        <div className="text-[11px] text-charcoal-muted font-medium">Expected Criteria</div>
                        <div className="font-mono text-xs mt-1 text-charcoal">
                          {tc.expect_failure ? (
                            <span className="text-warning flex items-center gap-1">
                              <AlertTriangle className="w-3.5 h-3.5" />
                              <span>Graceful rejection at {tc.expected_failure_node || 'validation'}</span>
                            </span>
                          ) : (
                            <span>Revenue: ${Number(tc.expected_output.total_revenue || 0).toLocaleString()} (Valid Rows: {String(tc.expected_output.valid_rows_count || 'ALL')})</span>
                          )}
                        </div>
                      </div>

                      <div className="p-3 bg-card border border-border rounded-xl">
                        <div className="text-[11px] text-charcoal-muted font-medium">Actual Outcome</div>
                        <div className="font-mono text-xs mt-1">
                          {res ? (
                            <span className={res.passed ? 'text-forest font-semibold' : 'text-danger font-semibold'}>
                              {res.passed ? 'Passed (Bit-For-Bit Oracle Match)' : 'Failed'}
                            </span>
                          ) : (
                            <span className="text-charcoal-muted">Pending execution</span>
                          )}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
};
