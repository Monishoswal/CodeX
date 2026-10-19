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
  const { activeStep, unlockedSteps, currentProject } = useProjectStore();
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
    <div className="flex h-screen w-screen overflow-hidden bg-[#F7F5EF] text-[#202A24] font-sans antialiased">
      <SidebarStepper />

      <div className="flex-1 flex flex-col min-w-0 overflow-hidden bg-[#F7F5EF]">
        {/* Top Studio Control Bar */}
        <header className="h-13 bg-[#FFFEFA] border-b border-[#E3E5DD] px-6 flex items-center justify-between shrink-0 z-10 shadow-subtle">
          <div className="flex items-center gap-3 text-xs min-w-0">
            <span className="font-semibold text-[#174C3C] flex items-center gap-1.5 tracking-tight">
              <Layers className="w-4 h-4 text-[#174C3C]" />
              <span>CodeX Studio</span>
            </span>
            <span className="text-[#CBD0C4]">/</span>
            <span className="font-medium text-[#68736B] truncate max-w-[200px]" title={currentProject?.name}>
              {currentProject?.name || 'Default Workspace'}
            </span>
            <span className="text-[#CBD0C4]">/</span>
            <span className="font-medium text-[#174C3C] bg-[#E4E8DF] border border-[#CBD7CE] px-2.5 py-0.5 rounded-full text-[11px] truncate">
              {getStepTitle()}
            </span>
          </div>

          <div className="flex items-center gap-3 text-xs">
            {user ? (
              <div className="flex items-center gap-2">
                <span className="text-xs text-[#202A24] flex items-center gap-1.5 bg-[#F3F3EC] border border-[#E3E5DD] px-3 py-1 rounded-lg">
                  <UserIcon className="w-3.5 h-3.5 text-[#174C3C]" />
                  <span className="truncate max-w-[120px] font-medium">{user.name}</span>
                </span>
                <button
                  type="button"
                  onClick={() => logout()}
                  className="text-xs font-medium text-[#68736B] hover:text-[#174C3C] px-2 py-1 rounded transition-colors"
                >
                  Sign Out
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setIsAuthModalOpen(true)}
                className="text-xs font-medium text-white bg-[#174C3C] hover:bg-[#103A2D] px-3.5 py-1.5 rounded-lg transition-colors flex items-center gap-1.5 shadow-sm"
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
        <footer className="h-7 bg-[#FFFEFA] border-t border-[#E3E5DD] px-6 flex items-center justify-between shrink-0 text-[11px] text-[#68736B] z-10 select-none">
          <div className="flex items-center gap-3">
            <span className="font-medium text-[#202A24]">AI Workflow Studio</span>
            <span className="text-[#CBD0C4]">•</span>
            <span className="hidden sm:inline">Press [Ctrl + Enter] to compile</span>
          </div>
          <div className="flex items-center gap-3">
            <span>Verified Spec & Blueprints</span>
            <span className="text-[#CBD0C4]">•</span>
            <span className="text-[#287A50] font-medium flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-[#287A50]"></span>
              Ready
            </span>
          </div>
        </footer>
      </div>
    </div>
  );
};
