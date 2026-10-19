import React, { memo } from 'react';
import {
  FolderKanban,
  FileEdit,
  Lightbulb,
  Layers,
  FileCode,
  Network,
  CheckCircle2,
  Package,
  Lock,
  Leaf,
  Activity,
} from 'lucide-react';
import { useProjectStore } from '../../stores/useProjectStore';
import { StepId } from '../../types';
import { motion } from 'framer-motion';

interface StepDef {
  id: StepId;
  label: string;
  code: string;
  subtitle: string;
  icon: React.ComponentType<{ className?: string }>;
}

const STEPS: StepDef[] = [
  { id: 'projects', label: 'Projects', code: '00', subtitle: 'Manage workspaces', icon: FolderKanban },
  { id: 'describe', label: '1. Describe', code: '01', subtitle: 'Plain English intent', icon: FileEdit },
  { id: 'understanding', label: '2. Understand', code: '02', subtitle: 'Goal & rules breakdown', icon: Lightbulb },
  { id: 'recommendations', label: '3. Features', code: '03', subtitle: 'Capability toggles', icon: Layers },
  { id: 'specification', label: '4. Specification', code: '04', subtitle: 'Technical architecture', icon: FileCode },
  { id: 'workflow', label: '5. Workflow', code: '05', subtitle: 'Visual logic flow', icon: Network },
  { id: 'tests', label: '6. Tests', code: '06', subtitle: 'Scenario verification', icon: CheckCircle2 },
  { id: 'build', label: '7. Built App', code: '07', subtitle: 'Full-stack application', icon: Package },
];

export const SidebarStepper: React.FC = memo(() => {
  const {
    activeStep,
    setActiveStep,
    unlockedSteps,
    completedSteps,
    currentProject,
    promptInput,
    productUnderstanding,
    compiledWorkflow,
    generatedTests,
    testResults,
    generatedManifest,
    selectedProvider,
  } = useProjectStore();

  const isStepCompleted = (stepId: StepId): boolean => {
    if (!completedSteps.has(stepId)) return false;
    switch (stepId) {
      case 'projects':
        return !!currentProject;
      case 'describe':
        return Boolean(promptInput?.trim() && productUnderstanding);
      case 'understanding':
        return Boolean(productUnderstanding && completedSteps.has('understanding'));
      case 'recommendations':
        return Boolean(productUnderstanding && completedSteps.has('recommendations'));
      case 'specification':
        return Boolean(compiledWorkflow && completedSteps.has('specification'));
      case 'workflow':
        return Boolean(compiledWorkflow && completedSteps.has('workflow'));
      case 'tests':
        return Boolean((generatedTests?.length > 0 || testResults?.length > 0) && completedSteps.has('tests'));
      case 'build':
        return Boolean(generatedManifest && completedSteps.has('build'));
      default:
        return false;
    }
  };

  return (
    <aside className="w-64 border-r border-[#123E31] bg-[#174C3C] flex flex-col h-screen select-none z-20 shrink-0 text-[#F7F5EF] font-sans">
      {/* Studio Brand Header */}
      <div className="p-4 border-b border-[#1E5443] bg-[#144234]">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div
              aria-label="CodeX Logo"
              className="w-8 h-8 rounded-lg bg-[#E4E8DF] text-[#174C3C] flex items-center justify-center font-bold text-sm shadow-sm"
            >
              <Leaf className="w-4 h-4 text-[#174C3C]" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <h1 className="text-sm font-semibold text-[#F7F5EF] tracking-wide">CodeX</h1>
                <span className="text-[10px] bg-[#28624E] text-[#E4E8DF] px-1.5 py-0.2 rounded font-medium">
                  Studio
                </span>
              </div>
              <p className="text-[11px] text-[#A3C2B3] mt-0.5">
                AI Workflow Platform
              </p>
            </div>
          </div>
          <div className="w-2 h-2 rounded-full bg-[#76B69A] shadow-[0_0_8px_rgba(118,182,154,0.6)]" title="System Ready" />
        </div>

        {/* Active Workspace Pill */}
        <div className="mt-3.5 p-2.5 bg-[#103A2D] border border-[#1E5443] rounded-lg flex items-center justify-between text-xs">
          <div className="min-w-0 pr-2">
            <div className="text-[10px] uppercase font-medium tracking-wider text-[#A3C2B3]">WORKSPACE</div>
            <div className="text-xs font-medium text-[#F7F5EF] truncate mt-0.5" title={currentProject?.name}>
              {currentProject?.name ?? 'Default Workspace'}
            </div>
          </div>
          <button
            type="button"
            onClick={() => setActiveStep('projects')}
            className="text-[10px] uppercase tracking-wider text-[#E4E8DF] hover:text-white bg-[#174C3C] hover:bg-[#28624E] border border-[#28624E] px-2 py-0.5 rounded transition-colors"
          >
            Switch
          </button>
        </div>
      </div>

      {/* Stepper Navigation */}
      <nav className="flex-1 overflow-y-auto p-2.5 space-y-1 custom-scroll" aria-label="Pipeline navigation">
        <div className="px-2.5 py-2 text-[10px] font-semibold uppercase tracking-wider text-[#A3C2B3] flex items-center justify-between">
          <span>PIPELINE STAGES</span>
          <span className="text-[10px] text-[#76B69A] font-mono">08</span>
        </div>

        {STEPS.map((step) => {
          const isUnlocked = unlockedSteps.has(step.id);
          const isCompleted = isStepCompleted(step.id);
          const isClickable = isUnlocked || isCompleted || step.id === 'projects' || step.id === 'describe';
          const isActive = activeStep === step.id;
          const Icon = step.icon;

          return (
            <motion.button
              key={step.id}
              onClick={() => isClickable && setActiveStep(step.id)}
              disabled={!isClickable}
              whileHover={isClickable && !isActive ? { x: 2, transition: { duration: 0.15 } } : {}}
              whileTap={isClickable ? { scale: 0.98 } : {}}
              className={`w-full group text-left px-3 py-2.5 text-xs relative flex items-center justify-between rounded-lg transition-colors overflow-hidden ${
                isActive
                  ? 'text-[#F7F5EF] font-medium shadow-sm'
                  : isClickable
                  ? 'text-[#E4E8DF] hover:bg-[#1E5443]/60 hover:text-white'
                  : 'text-[#68736B] cursor-not-allowed opacity-40'
              }`}
            >
              {isActive && (
                <motion.div
                  layoutId="sidebarActivePill"
                  transition={{ type: 'spring', stiffness: 450, damping: 35 }}
                  className="absolute inset-0 bg-[#28624E] border-l-2 border-[#76B69A] rounded-lg z-0"
                />
              )}
              <div className="flex items-center gap-2.5 min-w-0 relative z-10">
                <span className={`text-[10px] font-mono font-medium ${isActive ? 'text-[#76B69A]' : 'text-[#A3C2B3]'}`}>
                  [{step.code}]
                </span>
                <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-[#76B69A]' : 'text-[#A3C2B3] group-hover:text-white'}`} />
                <div className="min-w-0">
                  <div className="truncate text-xs font-medium">{step.label}</div>
                  <div className={`text-[10px] truncate mt-0.5 ${isActive ? 'text-[#CBD7CE]' : 'text-[#A3C2B3]'}`}>
                    {step.subtitle}
                  </div>
                </div>
              </div>

              {/* Status Indicator */}
              <div className="flex items-center pl-2 shrink-0 relative z-10">
                {isActive ? (
                  <span className="w-1.5 h-1.5 rounded-full bg-[#76B69A] shadow-[0_0_6px_#76B69A]" />
                ) : isCompleted ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-[#76B69A]" />
                ) : !isClickable ? (
                  <Lock className="w-3 h-3 text-[#68736B]" />
                ) : (
                  <span className="text-[10px] text-[#A3C2B3] font-mono">•</span>
                )}
              </div>
            </motion.button>
          );
        })}
      </nav>

      {/* Engine Status Footer */}
      <div className="p-3 border-t border-[#1E5443] bg-[#144234] text-xs">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#76B69A] opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-[#76B69A]"></span>
            </span>
            <span className="text-[11px] font-medium text-[#F7F5EF] flex items-center gap-1.5">
              <Activity className="w-3.5 h-3.5 text-[#76B69A]" />
              <span>Engine: Ready</span>
              <span className="text-[9px] text-[#A3C2B3] font-mono">
                ({selectedProvider === 'openai' ? 'OpenAI' : selectedProvider === 'groq' ? 'Groq' : 'Gemini'})
              </span>
            </span>
          </div>

          <div className="flex items-center gap-0.5 h-3" title="Workflow Replay Engine">
            {[0.4, 0.9, 0.6, 1.0, 0.5, 0.8, 0.3].map((val, i) => (
              <motion.span
                key={i}
                animate={{ scaleY: [0.25, val, 0.15] }}
                transition={{
                  repeat: Infinity,
                  duration: 1.1 + i * 0.12,
                  ease: 'easeInOut',
                }}
                className="w-0.5 h-full bg-[#76B69A] origin-bottom rounded-full"
              />
            ))}
          </div>
        </div>
        <div className="text-[10px] text-[#A3C2B3] mt-2 flex items-center justify-between">
          <span>Verified Logic</span>
          <span>Workflow Replay</span>
        </div>
      </div>
    </aside>
  );
});

SidebarStepper.displayName = 'SidebarStepper';
