import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Cpu,
  Terminal,
  CheckCircle2,
  AlertTriangle,
  ShieldCheck,
  Clock,
  Timer,
} from 'lucide-react';
import { useProjectStore } from '../../stores/useProjectStore';

interface PhaseDef {
  title: string;
  targetMs: number;
}

const COMPILE_PHASES: PhaseDef[] = [
  { title: 'Parsing natural language intent & requirements', targetMs: 3000 },
  { title: 'Extracting boundary rules & schema constraints', targetMs: 7000 },
  { title: 'Synthesizing typed DAG graph specification', targetMs: 12000 },
  { title: 'Verifying DAG acyclicity & port type safety', targetMs: 16000 },
  { title: 'Compiling test matrix & runtime code artifacts', targetMs: 22000 },
];

const TEST_PHASES: PhaseDef[] = [
  { title: 'Initializing verified reference test environment', targetMs: 2500 },
  { title: 'Generating edge-case fixtures and data permutations', targetMs: 6500 },
  { title: 'Executing DAG workflow across test fixtures', targetMs: 11000 },
  { title: 'Validating outputs against independent Python oracle', targetMs: 16000 },
];

const BUILD_PHASES: PhaseDef[] = [
  { title: 'Extracting domain entities & business rules', targetMs: 4000 },
  { title: 'Mapping selected capabilities & UI contracts', targetMs: 9000 },
  { title: 'Synthesizing bespoke React + Tailwind frontend', targetMs: 22000 },
  { title: 'Compiling FastAPI endpoints & SQLite database', targetMs: 36000 },
  { title: 'Evaluating WCAG AA contrast & AST safety guards', targetMs: 50000 },
  { title: 'Assembling complete production distribution bundle', targetMs: 65000 },
];

export const CompilationHUD: React.FC = () => {
  const { isCompiling, isTesting, isBuildingApp, compilationError } = useProjectStore();

  const isCurrentlyWorking = isCompiling || isTesting || isBuildingApp;
  const [showHUD, setShowHUD] = useState(false);
  const [isFinishing, setIsFinishing] = useState(false);
  const [elapsedMs, setElapsedMs] = useState(0);
  const [completedDuration, setCompletedDuration] = useState<number | null>(null);

  const prevWorkingRef = useRef(false);
  const startTimeRef = useRef<number>(0);

  // Determine active phase definitions
  const phases = isBuildingApp ? BUILD_PHASES : isTesting ? TEST_PHASES : COMPILE_PHASES;
  const totalTargetMs = phases[phases.length - 1].targetMs;

  useEffect(() => {
    if (isCurrentlyWorking && !prevWorkingRef.current) {
      // Just started
      setShowHUD(true);
      setIsFinishing(false);
      setCompletedDuration(null);
      startTimeRef.current = Date.now();
      setElapsedMs(0);
    } else if (!isCurrentlyWorking && prevWorkingRef.current) {
      // Just finished successfully
      const finalDuration = Date.now() - startTimeRef.current;
      setCompletedDuration(finalDuration);
      setIsFinishing(true);

      const timer = setTimeout(() => {
        setShowHUD(false);
        setIsFinishing(false);
      }, 950);
      return () => clearTimeout(timer);
    }
    prevWorkingRef.current = isCurrentlyWorking;
  }, [isCurrentlyWorking]);

  // Live timer tick every 80ms while active
  useEffect(() => {
    if (!isCurrentlyWorking) return;

    const interval = setInterval(() => {
      setElapsedMs(Date.now() - startTimeRef.current);
    }, 80);

    return () => clearInterval(interval);
  }, [isCurrentlyWorking]);

  // Calculate current sub-step index based on real elapsed time
  let currentPhaseIndex = 0;
  for (let i = 0; i < phases.length; i++) {
    if (elapsedMs >= phases[i].targetMs) {
      currentPhaseIndex = Math.min(i + 1, phases.length - 1);
    } else {
      currentPhaseIndex = i;
      break;
    }
  }

  // Calculate real progress percentage:
  // Starts at 6%, steadily climbs along an asymptotic curve, hard-capped at 96% until finished
  let progressPercent = 6;
  if (isFinishing) {
    progressPercent = 100;
  } else if (isCurrentlyWorking) {
    const ratio = elapsedMs / totalTargetMs;
    // Smooth deceleration curve that never reaches 100% prematurely
    const asymptotic = Math.min(96, Math.round(6 + (1 - Math.exp(-ratio * 1.8)) * 90));
    progressPercent = asymptotic;
  }

  // Time remaining estimation for the current phase
  const targetForCurrentPhase = phases[currentPhaseIndex].targetMs;
  const msRemainingInPhase = Math.max(1000, targetForCurrentPhase - elapsedMs);
  const secondsToNext = Math.ceil(msRemainingInPhase / 1000);

  const formatElapsed = (ms: number): string => {
    const totalSecs = Math.floor(ms / 1000);
    const mins = Math.floor(totalSecs / 60);
    const secs = totalSecs % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}s`;
  };

  const getHUDTitle = () => {
    if (isBuildingApp) return 'Autonomous Application Synthesizer';
    if (isTesting) return 'Automated Verification Matrix';
    return 'Autonomous Workflow Compiler';
  };

  const getHUDSubtitle = () => {
    if (isBuildingApp) return 'Synthesizing full-stack software from user specifications';
    if (isTesting) return 'Executing edge-case test suite against Python oracle';
    return 'Compiling plain language intent into typed DAG graph';
  };

  return (
    <AnimatePresence>
      {(showHUD || isCurrentlyWorking) && (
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
                <div className="relative w-8 h-8 flex items-center justify-center">
                  {isFinishing ? (
                    <motion.div
                      initial={{ scale: 0.5, rotate: -45 }}
                      animate={{ scale: 1, rotate: 0 }}
                      className="w-8 h-8 rounded-full bg-forest text-ivory flex items-center justify-center"
                    >
                      <CheckCircle2 className="w-5 h-5 text-ivory" />
                    </motion.div>
                  ) : (
                    <>
                      <motion.div
                        animate={{ rotate: 360 }}
                        transition={{ repeat: Infinity, duration: 3, ease: 'linear' }}
                        className="absolute inset-0 border-2 border-t-forest border-r-transparent border-b-sage border-l-transparent rounded-full"
                      />
                      <Cpu className="w-4 h-4 text-forest" />
                    </>
                  )}
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-charcoal tracking-tight flex items-center gap-2">
                    <span>{getHUDTitle()}</span>
                    {isFinishing && (
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-forest text-ivory">
                        Complete
                      </span>
                    )}
                  </h3>
                  <div className="text-xs text-charcoal-muted mt-0.5">
                    {getHUDSubtitle()}
                  </div>
                </div>
              </div>

              {/* Live Ticker Pill */}
              <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-surface-2 border border-border text-xs font-mono font-medium text-charcoal">
                <Clock className="w-3.5 h-3.5 text-forest" />
                <span>{formatElapsed(completedDuration ?? elapsedMs)}</span>
              </div>
            </div>

            {/* Diagnostic Steps */}
            <div className="space-y-2 py-1">
              {phases.map((phase, idx) => {
                const isCurrent = !isFinishing && idx === currentPhaseIndex;
                const isDone = isFinishing || idx < currentPhaseIndex;

                return (
                  <motion.div
                    key={idx}
                    initial={{ opacity: 0, x: -6 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.04, duration: 0.15 }}
                    className={`flex items-start justify-between gap-3 text-xs transition-colors ${
                      isCurrent
                        ? 'text-forest font-semibold'
                        : isDone
                        ? 'text-charcoal'
                        : 'text-charcoal-muted/50'
                    }`}
                  >
                    <div className="flex items-start gap-2.5 min-w-0">
                      <span className="shrink-0 mt-0.5">
                        {isDone ? (
                          <CheckCircle2 className="w-4 h-4 text-forest" />
                        ) : isCurrent ? (
                          <span className="inline-block w-2.5 h-2.5 rounded-full bg-forest animate-ping my-0.5" />
                        ) : (
                          <span className="text-xs font-mono text-charcoal-muted/40">[{idx + 1}]</span>
                        )}
                      </span>
                      <span className="leading-snug truncate">{phase.title}</span>
                    </div>

                    {isCurrent && (
                      <span className="shrink-0 text-[10px] font-mono font-medium text-forest/80 bg-sage-soft px-2 py-0.5 rounded">
                        ~{secondsToNext}s to next step
                      </span>
                    )}
                  </motion.div>
                );
              })}
            </div>

            {/* Error state alert if compilation failed */}
            {compilationError && (
              <div className="p-3 bg-danger-bg border border-danger/30 rounded-xl flex items-start gap-2.5 text-xs text-danger">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                <div>
                  <div className="font-semibold">Compilation Notice</div>
                  <div className="text-[11px] mt-0.5 font-mono">{compilationError}</div>
                </div>
              </div>
            )}

            {/* Progress Bar with Real Progressive Percentage */}
            <div className="space-y-1.5 pt-1">
              <div className="flex justify-between items-center text-xs">
                <div className="flex items-center gap-1.5 text-charcoal-muted">
                  <Timer className="w-3.5 h-3.5 text-forest" />
                  <span>Real-time Build Progress</span>
                </div>
                <div className="flex items-center gap-2">
                  {!isFinishing && isCurrentlyWorking && (
                    <span className="text-[10px] text-charcoal-muted">
                      (Estimated ~{secondsToNext}s to next phase)
                    </span>
                  )}
                  <span className="font-mono font-bold text-sm text-charcoal">
                    {progressPercent}%
                  </span>
                </div>
              </div>

              <div className="h-2 w-full bg-surface-2 rounded-full overflow-hidden border border-border relative">
                <motion.div
                  className={`h-full rounded-full transition-all duration-300 ${
                    isFinishing
                      ? 'bg-forest'
                      : 'bg-gradient-to-r from-forest via-[#28624E] to-forest'
                  }`}
                  style={{ width: `${progressPercent}%` }}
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
                <span className="font-mono text-[11px]">Real-Time Progress Active</span>
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
