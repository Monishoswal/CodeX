import { create } from 'zustand';
import {
  Project,
  StepId,
  ProductUnderstanding,
  CompilationResult,
  RepairAttempt,
  TestCaseModel,
  TestResultModel,
  TestSuiteResultModel,
} from '../types';
import { API_BASE } from '../api/config';

export const PIPELINE_ORDER: StepId[] = [
  'projects',
  'describe',
  'understanding',
  'recommendations',
  'specification',
  'workflow',
  'tests',
  'build',
];

export interface AttachedFile {
  id: string;
  name: string;
  type: string;
}

interface ProjectState {
  currentProject: Project | null;
  activeStep: StepId;
  completedSteps: Set<StepId>;
  unlockedSteps: Set<StepId>;
  promptInput: string;
  sampleFileName: string | null;
  selectedProvider: 'gemini' | 'openai' | 'groq';
  attachedFiles: AttachedFile[];

  // Compiler state
  isCompiling: boolean;
  compilationError: string | null;
  productUnderstanding: ProductUnderstanding | null;
  clarificationAnswers: Record<string, string>;
  compiledWorkflow: Record<string, unknown> | null;
  repairHistory: RepairAttempt[];
  validationErrors: string[];
  compileDiagnostics: string;

  // Test suite state
  generatedTests: TestCaseModel[];
  testResults: TestResultModel[];
  isTesting: boolean;
  isFixingTests: boolean;
  fixSuccessMessage: string | null;
  testSuiteSummary: TestSuiteResultModel | null;

  // Generated Application Manifest & Run Records
  generatedManifest: Record<string, unknown> | null;
  setGeneratedManifest: (manifest: Record<string, unknown> | null) => void;
  workflowRunRecord: Record<string, unknown> | null;
  setWorkflowRunRecord: (record: Record<string, unknown> | null) => void;
  isBuildingApp: boolean;
  setIsBuildingApp: (building: boolean) => void;

  setCurrentProject: (project: Project | null) => void;
  setActiveStep: (step: StepId) => void;
  completeStep: (step: StepId) => void;
  unlockStep: (step: StepId) => void;
  setPromptInput: (prompt: string) => void;
  setSampleFileName: (name: string | null) => void;
  setSelectedProvider: (provider: 'gemini' | 'openai' | 'groq') => void;
  setClarificationAnswer: (questionId: string, answer: string) => void;
  setProductUnderstanding: (understanding: ProductUnderstanding) => void;
  setCompiledWorkflow: (workflow: Record<string, unknown> | null) => void;
  setAttachedFiles: (files: AttachedFile[]) => void;
  addAttachedFile: (file: AttachedFile) => void;
  removeAttachedFile: (id: string) => void;

  interpretPrompt: () => Promise<void>;
  compileWorkflow: () => Promise<boolean>;
  fetchOrGenerateTests: () => Promise<void>;
  executeTestSuite: () => Promise<boolean>;
  fixFailingTests: (testId?: string) => Promise<boolean>;
  resetProjectState: () => void;
  verifyServerSession: (serverInstanceId: string) => void;
}


export function getInitialProjectName(prompt: string, goal?: string): string {
  if (goal && goal.trim().length > 0) {
    return goal.slice(0, 50).trim();
  }
  const rawTitle = (prompt || 'Custom Project')
    .replace(/^(build|create|make|design|develop|whenever)\s+(a|an|the)?\s*/i, '')
    .split(/[.,;!?\n]/)[0]
    .trim();
  return rawTitle.length > 2
    ? rawTitle.charAt(0).toUpperCase() + rawTitle.slice(1, 50)
    : 'Custom Project';
}

const STORAGE_KEY = 'codex_project_store_v3';

interface SerializedPersistedState {
  currentProject: Project | null;
  activeStep: StepId;
  completedSteps: StepId[];
  unlockedSteps: StepId[];
  promptInput: string;
  sampleFileName: string | null;
  selectedProvider?: 'gemini' | 'openai' | 'groq';
  productUnderstanding: ProductUnderstanding | null;
  clarificationAnswers: Record<string, string>;
  compiledWorkflow: Record<string, unknown> | null;
  attachedFiles?: AttachedFile[];
  generatedTests?: TestCaseModel[];
  testResults?: TestResultModel[];
  testSuiteSummary?: TestSuiteResultModel | null;
  generatedManifest?: Record<string, unknown> | null;
  workflowRunRecord?: Record<string, unknown> | null;
}

function loadPersistedState(): Partial<ProjectState> {
  if (typeof window === 'undefined') return {};
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY) || localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed: SerializedPersistedState = JSON.parse(raw);
    const restored: Partial<ProjectState> = {};
    if (parsed.currentProject) restored.currentProject = parsed.currentProject;
    if (parsed.activeStep) restored.activeStep = parsed.activeStep;
    if (parsed.promptInput !== undefined) restored.promptInput = parsed.promptInput;
    if (parsed.sampleFileName !== undefined) restored.sampleFileName = parsed.sampleFileName;
    if (parsed.selectedProvider) restored.selectedProvider = parsed.selectedProvider;
    if (parsed.productUnderstanding) restored.productUnderstanding = parsed.productUnderstanding;
    if (parsed.clarificationAnswers) restored.clarificationAnswers = parsed.clarificationAnswers;
    if (parsed.compiledWorkflow) restored.compiledWorkflow = parsed.compiledWorkflow;
    if (Array.isArray(parsed.attachedFiles)) restored.attachedFiles = parsed.attachedFiles;
    if (Array.isArray(parsed.generatedTests)) restored.generatedTests = parsed.generatedTests;
    if (Array.isArray(parsed.testResults)) restored.testResults = parsed.testResults;
    if (parsed.testSuiteSummary) restored.testSuiteSummary = parsed.testSuiteSummary;
    if (parsed.generatedManifest) restored.generatedManifest = parsed.generatedManifest;
    if (parsed.workflowRunRecord) restored.workflowRunRecord = parsed.workflowRunRecord;

    const unlocked = new Set<StepId>(['projects', 'describe']);
    if (Array.isArray(parsed.unlockedSteps)) {
      parsed.unlockedSteps.forEach((s) => unlocked.add(s));
    }
    restored.unlockedSteps = unlocked;

    const completed = new Set<StepId>();
    if (Array.isArray(parsed.completedSteps)) {
      parsed.completedSteps.forEach((s) => {
        // Guard against showing tick for unreached steps with no artifacts
        if (s === 'projects' && !parsed.currentProject) return;
        if (s === 'describe' && (!parsed.promptInput?.trim() || !parsed.productUnderstanding)) return;
        if (s === 'understanding' && !parsed.productUnderstanding) return;
        if (s === 'recommendations' && !parsed.productUnderstanding) return;
        if (s === 'specification' && !parsed.compiledWorkflow) return;
        if (s === 'workflow' && !parsed.compiledWorkflow) return;
        if (s === 'tests' && (!parsed.generatedTests?.length && !parsed.testResults?.length)) return;
        if (s === 'build' && !parsed.generatedManifest) return;
        completed.add(s);
      });
    }
    restored.completedSteps = completed;

    return restored;
  } catch {
    return {};
  }
}

function clearPersistedState() {
  if (typeof window === 'undefined') return;
  try {
    sessionStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // Ignore storage errors
  }
}

function persistStoreState(state: ProjectState) {
  if (typeof window === 'undefined') return;
  try {
    const payload: SerializedPersistedState = {
      currentProject: state.currentProject,
      activeStep: state.activeStep,
      completedSteps: Array.from(state.completedSteps),
      unlockedSteps: Array.from(state.unlockedSteps),
      promptInput: state.promptInput,
      sampleFileName: state.sampleFileName,
      selectedProvider: state.selectedProvider,
      productUnderstanding: state.productUnderstanding,
      clarificationAnswers: state.clarificationAnswers,
      compiledWorkflow: state.compiledWorkflow,
      attachedFiles: state.attachedFiles,
      generatedTests: state.generatedTests,
      testResults: state.testResults,
      testSuiteSummary: state.testSuiteSummary,
      generatedManifest: state.generatedManifest,
      workflowRunRecord: state.workflowRunRecord,
    };
    const serialized = JSON.stringify(payload);
    sessionStorage.setItem(STORAGE_KEY, serialized);
    localStorage.setItem(STORAGE_KEY, serialized);
  } catch {
    // Ignore storage quota warnings
  }
}


const initialSaved = loadPersistedState();

export const useProjectStore = create<ProjectState>((set, get) => ({
  currentProject: initialSaved.currentProject || null,
  activeStep: initialSaved.activeStep || (initialSaved.currentProject ? 'describe' : 'projects'),
  completedSteps: initialSaved.completedSteps || new Set<StepId>([]),
  unlockedSteps: initialSaved.unlockedSteps || new Set<StepId>(['projects', 'describe']),
  promptInput: initialSaved.promptInput ?? '',
  sampleFileName: initialSaved.sampleFileName ?? null,
  selectedProvider: 'gemini',
  attachedFiles: initialSaved.attachedFiles || [],

  isCompiling: false,
  compilationError: null,
  productUnderstanding: initialSaved.productUnderstanding || null,
  clarificationAnswers: initialSaved.clarificationAnswers || {},
  compiledWorkflow: initialSaved.compiledWorkflow || null,
  repairHistory: [],
  validationErrors: [],
  compileDiagnostics: '',

  generatedTests: initialSaved.generatedTests || [],
  testResults: initialSaved.testResults || [],
  isTesting: false,
  isFixingTests: false,
  fixSuccessMessage: null,
  testSuiteSummary: initialSaved.testSuiteSummary || null,

  generatedManifest: initialSaved.generatedManifest || null,
  setGeneratedManifest: (manifest) => {
    set((state) => {
      const next = { generatedManifest: manifest };
      persistStoreState({ ...state, ...next });
      return next;
    });
  },

  workflowRunRecord: initialSaved.workflowRunRecord || null,
  setWorkflowRunRecord: (record) => {
    set((state) => {
      const next = { workflowRunRecord: record };
      persistStoreState({ ...state, ...next });
      return next;
    });
  },
  isBuildingApp: false,
  setIsBuildingApp: (building) => set({ isBuildingApp: building }),

  setCurrentProject: (project) => {
    if (!project) {
      set((state) => {
        const nextState = {
          currentProject: null,
          promptInput: '',
          sampleFileName: null,
          productUnderstanding: null,
          unlockedSteps: new Set<StepId>(['projects', 'describe']),
          completedSteps: new Set<StepId>(['projects']),
          compiledWorkflow: null,
          generatedTests: [],
          testResults: [],
          testSuiteSummary: null,
          generatedManifest: null,
          workflowRunRecord: null,
          attachedFiles: [],
        };
        persistStoreState({ ...state, ...nextState });
        return nextState;
      });
      return;
    }

    let understanding: ProductUnderstanding | null = null;
    const rawDomainJson = (project as unknown as Record<string, unknown>).domain_analysis_json;
    if (typeof rawDomainJson === 'string' && rawDomainJson.trim()) {
      try {
        const parsed = JSON.parse(rawDomainJson);
        if (parsed && typeof parsed === 'object' && parsed.goal) {
          understanding = parsed;
        }
      } catch {
        // fallback
      }
    }

    const isFullyBuilt = project.status === 'completed' || project.status === 'ready' || (typeof project.current_step === 'number' && project.current_step >= 7);
    const stepNum = isFullyBuilt ? PIPELINE_ORDER.length - 1 : (typeof project.current_step === 'number' ? project.current_step : 1);
    const maxIdx = Math.max(1, Math.min(stepNum, PIPELINE_ORDER.length - 1));
    const nextUnlocked = new Set<StepId>(['projects', 'describe']);
    for (let i = 0; i <= maxIdx; i++) {
      nextUnlocked.add(PIPELINE_ORDER[i]);
    }
    const nextCompleted = new Set<StepId>(['projects']);
    if (project.prompt?.trim() && understanding) {
      nextCompleted.add('describe');
    }
    if (isFullyBuilt) {
      PIPELINE_ORDER.slice(0, maxIdx).forEach((s) => nextCompleted.add(s));
    }

    set((state) => {
      const nextState = {
        currentProject: project,
        promptInput: project.prompt || '',
        sampleFileName: null,
        productUnderstanding: understanding,
        unlockedSteps: nextUnlocked,
        completedSteps: nextCompleted,
        compiledWorkflow: null,
        generatedTests: [],
        testResults: [],
        testSuiteSummary: null,
        generatedManifest: null,
        workflowRunRecord: null,
        attachedFiles: [],
      };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    });
  },

  setActiveStep: (step) => {
    const stepIdx = PIPELINE_ORDER.indexOf(step);
    set((state) => {
      const nextUnlocked = new Set(state.unlockedSteps);
      nextUnlocked.add(step);
      // Ensure all preceding pipeline stages are unlocked so the user can freely review old steps
      if (stepIdx >= 0) {
        for (let i = 0; i <= stepIdx; i++) {
          nextUnlocked.add(PIPELINE_ORDER[i]);
        }
      }
      const nextState = { activeStep: step, unlockedSteps: nextUnlocked };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    });
  },

  completeStep: (step) =>
    set((state) => {
      const nextCompleted = new Set(state.completedSteps);
      nextCompleted.add(step);
      const nextUnlocked = new Set(state.unlockedSteps);
      nextUnlocked.add(step);
      const stepIdx = PIPELINE_ORDER.indexOf(step);
      if (stepIdx >= 0 && stepIdx + 1 < PIPELINE_ORDER.length) {
        nextUnlocked.add(PIPELINE_ORDER[stepIdx + 1]);
      }
      const nextState = { completedSteps: nextCompleted, unlockedSteps: nextUnlocked };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  unlockStep: (step) =>
    set((state) => {
      const nextUnlocked = new Set(state.unlockedSteps);
      nextUnlocked.add(step);
      const nextState = { unlockedSteps: nextUnlocked };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setPromptInput: (prompt) =>
    set((state) => {
      const nextState = { promptInput: prompt };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setSampleFileName: (name) =>
    set((state) => {
      const nextState = { sampleFileName: name };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setSelectedProvider: (provider) =>
    set((state) => {
      const nextState = { selectedProvider: provider };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setClarificationAnswer: (questionId, answer) =>
    set((state) => {
      const nextState = {
        clarificationAnswers: {
          ...state.clarificationAnswers,
          [questionId]: answer,
        },
      };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setProductUnderstanding: (understanding) =>
    set((state) => {
      const nextState = { productUnderstanding: understanding };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setCompiledWorkflow: (workflow) =>
    set((state) => {
      const nextState = { compiledWorkflow: workflow };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  setAttachedFiles: (files) =>
    set((state) => {
      const nextState = { attachedFiles: files };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  addAttachedFile: (file) =>
    set((state) => {
      const nextState = { attachedFiles: [...state.attachedFiles, file] };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  removeAttachedFile: (id) =>
    set((state) => {
      const nextState = { attachedFiles: state.attachedFiles.filter((f) => f.id !== id) };
      persistStoreState({ ...state, ...nextState });
      return nextState;
    }),

  interpretPrompt: async () => {
    const { promptInput, currentProject } = get();
    if (!promptInput.trim()) return;

    const initialName = getInitialProjectName(promptInput, currentProject?.name);

    set({
      isCompiling: true,
      compilationError: null,
    });

    try {
      const res = await fetch(`${API_BASE}/api/compiler/interpret`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt: promptInput,
          provider: get().selectedProvider || 'gemini',
        }),
      });

      if (res.ok) {
        const data: ProductUnderstanding = await res.json();
        const defaultAnswers: Record<string, string> = {};
        data.clarifications.forEach((q) => {
          defaultAnswers[q.id] = q.selected_choice || q.default_choice;
        });

        const updatedProject: Project = currentProject
          ? {
              ...currentProject,
              name: data.goal ? data.goal.slice(0, 45) : initialName,
              prompt: promptInput,
            }
          : {
              id: `proj-${Date.now()}`,
              name: data.goal ? data.goal.slice(0, 45) : initialName,
              prompt: promptInput,
              created_at: new Date().toISOString(),
              status: 'draft',
              current_step: 2,
            };

        const nextUnlocked = new Set(get().unlockedSteps);
        nextUnlocked.add('projects');
        nextUnlocked.add('describe');
        nextUnlocked.add('understanding');
        nextUnlocked.add('recommendations');
        const nextCompleted = new Set(get().completedSteps);
        nextCompleted.add('describe');

        set((state) => {
          const nextState = {
            currentProject: updatedProject,
            sampleFileName: state.attachedFiles.length > 0 ? state.attachedFiles[0].name : null,
            productUnderstanding: data,
            clarificationAnswers: defaultAnswers,
            isCompiling: false,
            compilationError: null,
            unlockedSteps: nextUnlocked,
            completedSteps: nextCompleted,
          };
          persistStoreState({ ...state, ...nextState });
          return nextState;
        });
      } else {
        const prov = get().selectedProvider || 'AI';
        const err = await res.json().catch(() => ({ detail: `${prov} interpretation failed` }));
        set({
          isCompiling: false,
          compilationError: err.detail || `${prov} API call failed. Please verify your API key settings.`,
        });
      }
    } catch (e: unknown) {
      const prov = get().selectedProvider || 'AI';
      set({
        isCompiling: false,
        compilationError:
          e instanceof Error ? e.message : `Network error communicating with ${prov} compiler service`,
      });
    }
  },

  compileWorkflow: async () => {
    const {
      promptInput,
      clarificationAnswers,
      selectedProvider,
      productUnderstanding,
      currentProject,
    } = get();
    set({ isCompiling: true, compilationError: null });

    try {
      const res = await fetch(`${API_BASE}/api/compiler/compile`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt: promptInput || currentProject?.prompt || 'Custom Software Pipeline',
          answers: clarificationAnswers,
          provider: selectedProvider,
          max_repairs: 3,
          understanding: productUnderstanding || undefined,
        }),
      });

      if (!res.ok) {
        throw new Error(`Compile failed: ${res.statusText}`);
      }

      const result: CompilationResult = await res.json();
      const wfObj = result.workflow || null;
      const wfName =
        wfObj && typeof wfObj.name === 'string' && wfObj.name.trim()
          ? wfObj.name
          : currentProject?.name || 'Custom Software Pipeline';

      set((state) => {
        const nextState = {
          compiledWorkflow: wfObj,
          currentProject: currentProject
            ? { ...currentProject, name: wfName, prompt: promptInput || currentProject.prompt }
            : null,
          validationErrors: result.validation_errors,
          repairHistory: result.repair_history,
          compileDiagnostics: result.diagnostics,
          isCompiling: false,
        };
        persistStoreState({ ...state, ...nextState });
        return nextState;
      });

      return result.success;
    } catch (e: unknown) {
      set({
        isCompiling: false,
        compilationError:
          e instanceof Error ? e.message : 'Unknown compilation error',
      });
      return false;
    }
  },

  fetchOrGenerateTests: async () => {
    let { compiledWorkflow } = get();
    if (!compiledWorkflow) {
      await get().compileWorkflow();
      compiledWorkflow = get().compiledWorkflow;
    }
    const { currentProject, promptInput, productUnderstanding } = get();
    const fallbackName = currentProject?.name || 'Custom Software Pipeline';
    const payloadWorkflow = compiledWorkflow || {
      id: 'wf-custom-pipeline-v1',
      name: fallbackName,
      description: currentProject?.prompt || fallbackName,
      version: 1,
      trigger: { id: 't1', type: 'manual_upload', config: {} },
      nodes: [
        {
          id: 'node-read',
          type: 'ingest.read_csv',
          label: `Ingest ${fallbackName} Records`,
          config: { delimiter: ',', encoding: 'utf-8', has_header: true },
          input_ports: [{ name: 'file', data_type: 'file' }],
          output_ports: [{ name: 'table', data_type: 'table' }],
        },
        {
          id: 'node-req',
          type: 'validate.required_fields',
          label: 'Validate Required Fields',
          config: { required_columns: ['date', 'amount'], rejection_strategy: 'drop' },
          input_ports: [{ name: 'table', data_type: 'table' }],
          output_ports: [{ name: 'table', data_type: 'table' }],
        },
        {
          id: 'node-type',
          type: 'validate.type_check',
          label: 'Type & Range Check',
          config: { column_types: { date: 'date', amount: 'number' }, coerce: true },
          input_ports: [{ name: 'table', data_type: 'table' }],
          output_ports: [{ name: 'table', data_type: 'table' }],
        },
        {
          id: 'node-filter',
          type: 'transform.filter',
          label: 'Filter Active Entries',
          config: { expression: 'amount > 0' },
          input_ports: [{ name: 'table', data_type: 'table' }],
          output_ports: [{ name: 'table', data_type: 'table' }],
        },
        {
          id: 'node-monthly',
          type: 'aggregate.monthly_totals',
          label: 'Monthly Progress & Score Totals',
          config: { date_column: 'date', amount_column: 'amount' },
          input_ports: [{ name: 'table', data_type: 'table' }],
          output_ports: [{ name: 'table', data_type: 'table' }],
        },
        {
          id: 'node-report',
          type: 'output.report',
          label: `Generate ${fallbackName} Report`,
          config: { title: `${fallbackName} Dashboard`, chart_type: 'bar' },
          input_ports: [{ name: 'table', data_type: 'table' }],
          output_ports: [{ name: 'report', data_type: 'report' }],
        },
      ],
      edges: [
        { from_node: 'node-read', from_port: 'table', to_node: 'node-req', to_port: 'table' },
        { from_node: 'node-req', from_port: 'table', to_node: 'node-type', to_port: 'table' },
        { from_node: 'node-type', from_port: 'table', to_node: 'node-filter', to_port: 'table' },
        { from_node: 'node-filter', from_port: 'table', to_node: 'node-monthly', to_port: 'table' },
        { from_node: 'node-monthly', from_port: 'table', to_node: 'node-report', to_port: 'table' },
      ],
    };

    try {
      const res = await fetch(`${API_BASE}/api/tests/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workflow: payloadWorkflow,
          prompt: promptInput || currentProject?.prompt || '',
          understanding: productUnderstanding || undefined,
          provider: get().selectedProvider || 'gemini',
        }),
      });
      if (res.ok) {
        const tests: TestCaseModel[] = await res.json();
        set((state) => {
          const nextState = { generatedTests: tests };
          persistStoreState({ ...state, ...nextState });
          return nextState;
        });
        return;
      }
      const err = await res.json().catch(() => ({ detail: 'Failed to generate test cases.' }));
      throw new Error(err.detail || 'Failed to generate test cases.');
    } catch (e: unknown) {
      console.error('Error generating tests:', e);
      throw e;
    }
  },

  executeTestSuite: async () => {
    let { compiledWorkflow } = get();
    if (!compiledWorkflow) {
      await get().compileWorkflow();
      compiledWorkflow = get().compiledWorkflow;
    }
    const { generatedTests } = get();
    if (!compiledWorkflow) {
      throw new Error('No workflow generated yet. Please complete the workflow step first.');
    }
    set({ isTesting: true });

    try {
      const res = await fetch(`${API_BASE}/api/tests/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workflow: compiledWorkflow,
          tests: generatedTests.length > 0 ? generatedTests : undefined,
          provider: get().selectedProvider || 'gemini',
        }),
      });

      if (res.ok) {
        const suite: TestSuiteResultModel = await res.json();
        set((state) => {
          const nextState = {
            testSuiteSummary: suite,
            testResults: suite.results,
            isTesting: false,
          };
          persistStoreState({ ...state, ...nextState });
          return nextState;
        });
        return suite.all_passed;
      }
      const err = await res.json().catch(() => ({ detail: 'Test execution failed.' }));
      set({ isTesting: false });
      throw new Error(err.detail || 'Test execution failed.');
    } catch (e: unknown) {
      set({ isTesting: false });
      throw e;
    }
  },

  fixFailingTests: async (testId?: string) => {
    let { compiledWorkflow } = get();
    if (!compiledWorkflow) {
      await get().compileWorkflow();
      compiledWorkflow = get().compiledWorkflow;
    }
    const { generatedTests, testResults, promptInput, productUnderstanding, selectedProvider } = get();
    if (generatedTests.length === 0) return false;

    set({ isFixingTests: true, fixSuccessMessage: null });

    try {
      const res = await fetch(`${API_BASE}/api/tests/fix`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workflow: compiledWorkflow,
          tests: generatedTests,
          test_results: testResults.length > 0 ? testResults : undefined,
          failing_test_ids: testId ? [testId] : undefined,
          prompt: promptInput,
          understanding: productUnderstanding || undefined,
          provider: selectedProvider || 'gemini',
        }),
      });

      if (res.ok) {
        const data = await res.json();
        set((state) => {
          const nextState: Partial<ProjectState> = {
            compiledWorkflow: data.repaired_workflow || state.compiledWorkflow,
            testSuiteSummary: data.updated_suite_result,
            testResults: data.updated_suite_result.results,
            isFixingTests: false,
            fixSuccessMessage: data.diff_summary || 'Issue successfully resolved and verified!',
          };
          if (data.updated_suite_result.all_passed) {
            const nextCompleted = new Set(state.completedSteps);
            nextCompleted.add('tests');
            const nextUnlocked = new Set(state.unlockedSteps);
            nextUnlocked.add('tests');
            nextUnlocked.add('build');
            nextState.completedSteps = nextCompleted;
            nextState.unlockedSteps = nextUnlocked;
          }
          persistStoreState({ ...state, ...nextState });
          return nextState;
        });
        return true;
      }
      const err = await res.json().catch(() => ({ detail: 'Failed to fix test failures.' }));
      set({ isFixingTests: false });
      throw new Error(err.detail || 'Failed to fix test failures.');
    } catch (e: unknown) {
      set({ isFixingTests: false });
      throw e;
    }
  },

  resetProjectState: () => {
    clearPersistedState();
    set({
      currentProject: null,
      activeStep: 'describe',
      completedSteps: new Set<StepId>([]),
      unlockedSteps: new Set<StepId>(['projects', 'describe']),
      promptInput: '',
      sampleFileName: null,
      selectedProvider: 'gemini',
      attachedFiles: [],
      isCompiling: false,
      compilationError: null,
      productUnderstanding: null,
      clarificationAnswers: {},
      compiledWorkflow: null,
      repairHistory: [],
      validationErrors: [],
      compileDiagnostics: '',
      generatedTests: [],
      testResults: [],
      isTesting: false,
      isFixingTests: false,
      fixSuccessMessage: null,
      testSuiteSummary: null,
      generatedManifest: null,
      workflowRunRecord: null,
    });
  },

  verifyServerSession: (serverInstanceId: string) => {
    if (typeof window === 'undefined' || !serverInstanceId) return;
    try {
      const storedId = localStorage.getItem('codex_server_instance_id');
      if (storedId && storedId !== serverInstanceId) {
        // Server was switched off / restarted: fresh start from scratch!
        localStorage.setItem('codex_server_instance_id', serverInstanceId);
        get().resetProjectState();
      } else {
        localStorage.setItem('codex_server_instance_id', serverInstanceId);
      }
    } catch {
      // Ignore storage errors
    }
  },
}));

