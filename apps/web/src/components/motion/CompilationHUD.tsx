import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Cpu, Terminal, CheckCircle2, AlertTriangle, ShieldCheck } from 'lucide-react';
import { useProjectStore } from '../../stores/useProjectStore';

const COMPILE_STEPS = [
  'Parsing natural language intent & data requirements',
  'Extracting boundary rules & schema constraints',
  'Synthesizing typed DAG graph specification',
  'Verifying DAG acyclicity & port type safety',
  'Compiling test matrix & runtime code artifacts',
];

const TEST_STEPS = [
  'Initializing verified reference environment',
  'Generating edge-case fixtures and data permutations',
  'Executing DAG workflow across test fixtures',
  'Validating outputs against independent Python oracle',
];

export const CompilationHUD: React.FC = () => {
  const { isCompiling, isTesting, compilationError } = useProjectStore();
  const [currentStepIndex, setCurrentStepIndex] = useState(0);

  const isActive = isCompiling || isTesting;
  const steps = isTesting ? TEST_STEPS : COMPILE_STEPS;

  useEffect(() => {
    if (!isActive) {
      setCurrentStepIndex(0);
      return;
    }

    const interval = setInterval(() => {
      setCurrentStepIndex((prev) => (prev < steps.length - 1 ? prev + 1 : prev));
    }, 850);

    return () => clearInterval(interval);
  }, [isActive, steps.length]);

  return (
    <AnimatePresence>
      {isActive && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-[#202A24]/40 backdrop-blur-sm select-none p-4"
        >
          {/* HUD Container */}
          <motion.div
            initial={{ scale: 0.96, y: 12, opacity: 0 }}
            animate={{ scale: 1, y: 0, opacity: 1 }}
            exit={{ scale: 0.96, y: 6, opacity: 0 }}
            transition={{ type: 'spring', damping: 28, stiffness: 320 }}
            className="relative w-full max-w-lg p-6 bg-card border border-border rounded-2xl shadow-xl space-y-5 text-charcoal font-sans"
          >
            {/* Top Bar with Rotating Kinetic Reticle */}
            <div className="flex items-center justify-between border-b border-border/80 pb-3.5">
              <div className="flex items-center gap-3">
                {/* Rotating kinetic ring */}
                <div className="relative w-7 h-7 flex items-center justify-center">
                  <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ repeat: Infinity, duration: 3.5, ease: 'linear' }}
                    className="absolute inset-0 border-2 border-t-forest border-r-transparent border-b-sage border-l-transparent rounded-full"
                  />
                  <Cpu className="w-4 h-4 text-forest" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-charcoal tracking-tight">
                    {isTesting ? 'Automated Verification Matrix' : 'Autonomous Workflow Compiler'}
                  </h3>
                  <div className="text-xs text-charcoal-muted mt-0.5">
                    {isTesting ? 'Evaluating against independent oracles' : 'Synthesizing DAG topology & typed ports'}
                  </div>
                </div>
              </div>

              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-sage-soft text-forest border border-sage-muted/50 flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-forest animate-pulse" />
                <span>Active</span>
              </span>
            </div>

            {/* Diagnostic Steps */}
            <div className="space-y-2.5 py-1">
              {steps.map((step, idx) => {
                const isCurrent = idx === currentStepIndex;
                const isDone = idx < currentStepIndex;

                return (
                  <motion.div
                    key={idx}
                    initial={{ opacity: 0, x: -6 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.05, duration: 0.18 }}
                    className={`flex items-start gap-3 text-xs transition-colors ${
                      isCurrent
                        ? 'text-forest font-semibold'
                        : isDone
                        ? 'text-charcoal'
                        : 'text-charcoal-muted/60'
                    }`}
                  >
                    <span className="shrink-0 mt-0.5">
                      {isDone ? (
                        <CheckCircle2 className="w-4 h-4 text-forest" />
                      ) : isCurrent ? (
                        <span className="inline-block w-2.5 h-2.5 rounded-full bg-forest animate-ping my-0.5" />
                      ) : (
                        <span className="text-xs font-mono text-charcoal-muted/40">[{idx + 1}]</span>
                      )}
                    </span>
                    <span className="leading-snug">{step}</span>
                  </motion.div>
                );
              })}
            </div>

            {/* Error state alert if compilation failed */}
            {compilationError && (
              <div className="p-3 bg-danger-bg border border-danger/30 rounded-xl flex items-start gap-2.5 text-xs text-danger">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                <div>
                  <div className="font-semibold">Compilation Paused</div>
                  <div className="text-[11px] mt-0.5 font-mono">{compilationError}</div>
                </div>
              </div>
            )}

            {/* Progress Bar */}
            <div className="space-y-1.5 pt-1">
              <div className="flex justify-between text-xs text-charcoal-muted">
                <span>Compilation Progress</span>
                <span className="font-mono font-medium text-charcoal">
                  {Math.round(((currentStepIndex + 1) / steps.length) * 100)}%
                </span>
              </div>
              <div className="h-1.5 w-full bg-surface-2 rounded-full overflow-hidden border border-border">
                <motion.div
                  className="h-full bg-gradient-to-r from-forest to-sage rounded-full"
                  initial={{ width: '0%' }}
                  animate={{
                    width: `${((currentStepIndex + 1) / steps.length) * 100}%`,
                  }}
                  transition={{ ease: [0.16, 1, 0.3, 1], duration: 0.4 }}
                />
              </div>
            </div>

            {/* Telemetry Footer */}
            <div className="flex items-center justify-between text-xs text-charcoal-muted pt-2 border-t border-border/70">
              <div className="flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5 text-forest" />
                <span>Verified AST Engine</span>
              </div>
              <div className="flex items-center gap-1">
                <Terminal className="w-3 h-3 text-sage" />
                <span className="font-mono text-[11px]">Zero-Eval Enforced</span>
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
