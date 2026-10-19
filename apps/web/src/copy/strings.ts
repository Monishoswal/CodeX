/**
 * Codex UI Copy Catalog
 * Centralizes all user-facing terminology in clean, calm, professional language.
 */

export const PRODUCT_NAME = 'Codex';

export const STRINGS = {
  app: {
    name: PRODUCT_NAME,
    tagline: 'Describe what you need. Get working software.',
    workspaceLabel: 'Workspace',
    defaultWorkspace: 'Untitled Workspace',
  },
  steps: {
    projects: {
      title: 'Projects',
      code: '00',
      subtitle: 'Manage your workspaces',
    },
    describe: {
      title: 'Describe',
      code: '01',
      subtitle: 'Explain your idea in plain words',
      heading: 'Describe what you want to build',
      description: `Tell ${PRODUCT_NAME} what your software should do, who will use it, and what data it handles.`,
    },
    understanding: {
      title: 'Review',
      code: '02',
      subtitle: 'Check goals, records and rules',
      heading: 'Review how we understood your idea',
      description: `Here is what ${PRODUCT_NAME} extracted from your description. Edit any field before moving on.`,
    },
    recommendations: {
      title: 'Features',
      code: '03',
      subtitle: 'Turn capabilities on or off',
      heading: 'Choose your features',
      description: `Toggle the capabilities you want included. Every active switch changes what ${PRODUCT_NAME} builds.`,
    },
    specification: {
      title: 'Plan',
      code: '04',
      subtitle: 'Inspect the technical architecture plan',
      heading: 'Technical Architecture & Plan',
      description: 'Structured AI specification representing data models, permissions, workflows, and business logic.',
    },
    workflow: {
      title: 'Workflows',
      code: '05',
      subtitle: 'AI-generated domain workflows',
      heading: 'Visual Logic Workflows',
      description: 'See how data and actions move through your application from intake to final outputs.',
    },
    tests: {
      title: 'Tests',
      code: '06',
      subtitle: 'Automated test suite & verification',
      heading: 'Verification & Test Suite',
      description: 'Automated tests verifying your data validation, business calculations, and acceptance criteria.',
    },
    build: {
      title: 'Built App',
      code: '07',
      subtitle: 'Ready to launch and use',
      heading: 'Your Software is Ready',
      description: 'Complete full-stack application with interactive UI, live database, and APIs.',
    },
  },
  status: {
    ready: 'Ready',
    connecting: 'Connecting...',
    saving: 'Saving...',
    saved: 'Saved',
    failed: 'Failed to process request',
    retry: 'Try again',
  },
  upload: {
    dropzoneTitle: 'Upload sample data or reference screenshots',
    dropzoneSubtitle: 'Drop sample data or PNG/JPG reference screens here',
    browseFiles: 'Browse files',
    attached: 'Attached',
  },
  errors: {
    network: `Could not connect to the ${PRODUCT_NAME} service. Please make sure the service is running.`,
    aiFailure: 'The AI could not interpret this description. Please revise your description or try again.',
    uploadFailed: 'Failed to upload attachment. Please check file type and size.',
    noApiKey: 'The AI service is not configured. Please provide an API key in Settings.',
  },
};
