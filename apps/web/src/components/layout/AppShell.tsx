import React, { useState, useEffect, useRef } from 'react';
import {
  Layers,
  LogIn,
  User as UserIcon,
} from 'lucide-react';
import { SidebarStepper } from './SidebarStepper';
import { useProjectStore } from '../../stores/useProjectStore';
import { useAuthStore } from '../../stores/useAuthStore';
import { StepId } from '../../types';
import { AuthModal } from '../auth/AuthModal';
import { ProjectsScreen } from '../screens/ProjectsScreen';
import { DescribeScreen } from '../screens/DescribeScreen';
import { UnderstandingScreen } from '../screens/UnderstandingScreen';
import { RecommendationsScreen } from '../screens/RecommendationsScreen';
import { SpecificationScreen } from '../screens/SpecificationScreen';
import { WorkflowScreen } from '../screens/WorkflowScreen';
import { TestsScreen } from '../screens/TestsScreen';
import { BuildScreen } from '../screens/BuildScreen';
import { KineticMeshBackground } from '../motion/KineticMeshBackground';
import { CompilationHUD } from '../motion/CompilationHUD';

export const AppShell: React.FC = () => {
  const { activeStep, unlockedSteps, currentProject, setActiveStep } = useProjectStore();
  const { user, logout } = useAuthStore();
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);

  // Retain all unlocked and visited screens in DOM so inputs, execution states, and built assets are preserved when going back/forward
  const [visitedSteps, setVisitedSteps] = useState<Set<StepId>>(() => new Set(['projects', activeStep]));
  const lastProjectIdRef = useRef(currentProject?.id);

  useEffect(() => {
    if (lastProjectIdRef.current !== currentProject?.id) {
      lastProjectIdRef.current = currentProject?.id;
      setVisitedSteps(new Set(['projects', activeStep]));
    } else {
      setVisitedSteps((prev) => {
        if (prev.has(activeStep)) return prev;
        const next = new Set(prev);
        next.add(activeStep);
        return next;
      });
    }
  }, [currentProject?.id, activeStep]);

  const isStepMounted = (step: StepId) => {
    return activeStep === step || visitedSteps.has(step) || unlockedSteps.has(step);
  };

  const getStepTitle = () => {
    switch (activeStep) {
      case 'projects':
        return 'Project Workspaces';
      case 'describe':
        return 'Stage 01 • Intent Description';
      case 'understanding':
        return 'Stage 02 • Rules Breakdown';
      case 'recommendations':
        return 'Stage 03 • Features & Capabilities';
      case 'specification':
        return 'Stage 04 • Technical Blueprint';
      case 'workflow':
        return 'Stage 05 • Visual Logic Flow';
      case 'tests':
        return 'Stage 06 • Test Verification';
      case 'build':
        return 'Stage 07 • Built Application';
      default:
        return 'Workflow Studio';
    }
  };


  return (
    <div className="flex h-screen w-screen overflow-hidden bg-bg text-text font-sans antialiased selection:bg-forest selection:text-white">
      <SidebarStepper />

      <div className="flex-1 flex flex-col min-w-0 overflow-hidden bg-bg">
        {/* Top Studio Control Bar */}
        <header className="h-14 bg-surface border-b border-border px-6 flex items-center justify-between shrink-0 z-10 shadow-subtle transition-colors">
          <div className="flex items-center gap-3 text-xs min-w-0">
            <button
              type="button"
              onClick={() => setActiveStep('projects')}
              className="font-semibold text-forest flex items-center gap-1.5 tracking-tight select-none hover:opacity-80 transition-opacity cursor-pointer"
            >
              <Layers className="w-4 h-4 text-forest" />
              <span>CodeX Studio</span>
            </button>
            <span className="text-border-bright">/</span>
            <button
              type="button"
              onClick={() => setActiveStep('projects')}
              className="font-medium text-text-muted hover:text-text truncate max-w-[220px] transition-colors cursor-pointer text-left"
              title={currentProject?.name}
            >
              {currentProject?.name || 'Default Workspace'}
            </button>
            <span className="text-border-bright">/</span>
            <span className="font-medium text-forest bg-sage-soft border border-sage-muted px-2.5 py-0.5 rounded-full text-[11px] truncate shadow-2xs">
              {getStepTitle()}
            </span>
          </div>

          <div className="flex items-center gap-3 text-xs">
            {user ? (
              <div className="flex items-center gap-2">
                <span className="text-xs text-text flex items-center gap-1.5 bg-surface-2 border border-border px-3 py-1 rounded-lg shadow-2xs">
                  <UserIcon className="w-3.5 h-3.5 text-forest" />
                  <span className="truncate max-w-[140px] font-medium">{user.name}</span>
                </span>
                <button
                  type="button"
                  onClick={() => logout()}
                  className="text-xs font-medium text-text-muted hover:text-forest hover:bg-surface-2 px-2.5 py-1 rounded-lg transition-all"
                >
                  Sign Out
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setIsAuthModalOpen(true)}
                className="text-xs font-semibold text-white bg-forest hover:bg-forest-hover px-4 py-1.5 rounded-lg transition-all flex items-center gap-1.5 shadow-sm active:scale-[0.98]"
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>Sign In</span>
              </button>
            )}
          </div>
        </header>

        {/* Account Authentication Modal */}
        <AuthModal
          isOpen={isAuthModalOpen}
          onClose={() => setIsAuthModalOpen(false)}
        />

        {/* Subtle Warm Canvas Background Mesh & Compilation HUD */}
        <KineticMeshBackground activeStep={activeStep} />
        <CompilationHUD />

        {/* Main Workspace Stage with Retained Screens */}
        <main className="flex-1 overflow-y-auto bg-transparent flex flex-col custom-scroll relative z-10">
          <div className={activeStep === 'projects' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
            <ProjectsScreen />
          </div>

          {isStepMounted('describe') && (
            <div className={activeStep === 'describe' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <DescribeScreen />
            </div>
          )}

          {isStepMounted('understanding') && (
            <div className={activeStep === 'understanding' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <UnderstandingScreen />
            </div>
          )}

          {isStepMounted('recommendations') && (
            <div className={activeStep === 'recommendations' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <RecommendationsScreen />
            </div>
          )}

          {isStepMounted('specification') && (
            <div className={activeStep === 'specification' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <SpecificationScreen />
            </div>
          )}

          {isStepMounted('workflow') && (
            <div className={activeStep === 'workflow' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <WorkflowScreen />
            </div>
          )}

          {isStepMounted('tests') && (
            <div className={activeStep === 'tests' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <TestsScreen />
            </div>
          )}

          {isStepMounted('build') && (
            <div className={activeStep === 'build' ? 'flex-1 flex flex-col min-w-0' : 'hidden'}>
              <BuildScreen />
            </div>
          )}
        </main>

        {/* Bottom Studio Status Footer */}
        <footer className="h-7 bg-surface border-t border-border px-6 flex items-center justify-between shrink-0 text-[11px] text-text-muted z-10 select-none">
          <div className="flex items-center gap-3">
            <span className="font-medium text-text">CodeX Platform</span>
            <span className="text-border-bright">•</span>
            <span className="hidden sm:inline">Press [Ctrl + Enter] to compile</span>
          </div>
          <div className="flex items-center gap-3">
            <span>Verified Spec &amp; Blueprints</span>
            <span className="text-border-bright">•</span>
            <span className="text-success font-medium flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-success"></span>
              Ready
            </span>
          </div>
        </footer>
      </div>
    </div>
  );
};
