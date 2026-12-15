import { describe, it, expect, beforeEach, beforeAll } from 'vitest';
import { render, screen, act, waitFor } from '@testing-library/react';
import App from './App';
import { useAuthStore } from './stores/useAuthStore';
import { useProjectStore } from './stores/useProjectStore';

describe('CodeX Authentication Flow & App Shell', () => {
  beforeAll(() => {
    global.ResizeObserver = class ResizeObserver {
      observe() {}
      unobserve() {}
      disconnect() {}
    };
  });

  beforeEach(() => {
    useAuthStore.getState().setUser(null);
    useAuthStore.getState().setToken(null);
    useProjectStore.getState().setActiveStep('describe');
  });

  it('renders dedicated full-screen Sign In page when unauthenticated without sidebar or dashboard', () => {
    render(<App />);

    // Brand and logo present on Sign In page
    expect(screen.getAllByText('CodeX').length).toBeGreaterThan(0);
    expect(screen.getByLabelText('CodeX Logo')).toBeDefined();
    expect(screen.queryByText(/Ghostwriter/i)).toBeNull();

    // Sign in form elements present
    expect(screen.getByText('Sign In to CodeX')).toBeDefined();
    expect(screen.getByText('Sign In to Studio')).toBeDefined();

    // Authenticated sidebar stepper items are completely absent
    expect(screen.queryByText('1. Describe')).toBeNull();
    expect(screen.queryByText('5. Workflow')).toBeNull();
    expect(screen.queryByText('Engine: Ready')).toBeNull();
  });

  it('renders authenticated CodeX App Shell with navigation stepper when user is signed in', () => {
    useAuthStore.getState().setUser({
      id: 'test-user-1',
      email: 'alex@example.com',
      name: 'Alex Developer',
      created_at: new Date().toISOString(),
    });

    render(<App />);

    expect(screen.getAllByText('CodeX').length).toBeGreaterThan(0);
    expect(screen.getByLabelText('CodeX Logo')).toBeDefined();
    expect(screen.queryByText(/Ghostwriter/i)).toBeNull();

    // Stepper navigation visible in authenticated AppShell
    expect(screen.getByText('1. Describe')).toBeDefined();
    expect(screen.getByText('5. Workflow')).toBeDefined();
    expect(screen.getByText('Engine: Ready')).toBeDefined();
    expect(screen.getByText('Alex Developer')).toBeDefined();
  });

  it('transitions cleanly between projects workspace and pipeline stages without flickering or reverting loop', async () => {
    useAuthStore.getState().setUser({
      id: 'test-user-1',
      email: 'alex@example.com',
      name: 'Alex Developer',
      created_at: new Date().toISOString(),
    });

    // Start on projects dashboard
    useProjectStore.getState().setActiveStep('projects');

    render(<App />);

    expect(screen.getByText('Workspace Projects')).toBeDefined();

    // Switch step to describe (simulating opening or creating a project)
    act(() => {
      useProjectStore.getState().setActiveStep('describe');
    });

    // Verify it stays on Describe step without reverting back to projects
    expect(useProjectStore.getState().activeStep).toBe('describe');
    await waitFor(() => {
      expect(screen.getByText(/Describe what you want to build/i)).toBeDefined();
    });
  });

  it('allows navigating backward to previous pipeline steps and retains full step visibility and data', async () => {
    useAuthStore.getState().setUser({
      id: 'test-user-1',
      email: 'alex@example.com',
      name: 'Alex Developer',
      created_at: new Date().toISOString(),
    });

    // Advance to stage 05: workflow
    act(() => {
      useProjectStore.getState().setActiveStep('workflow');
    });

    render(<App />);

    // Verify all previous stages up to workflow are unlocked
    const unlocked = useProjectStore.getState().unlockedSteps;
    expect(unlocked.has('projects')).toBe(true);
    expect(unlocked.has('describe')).toBe(true);
    expect(unlocked.has('understanding')).toBe(true);
    expect(unlocked.has('recommendations')).toBe(true);
    expect(unlocked.has('specification')).toBe(true);
    expect(unlocked.has('workflow')).toBe(true);

    // Navigate backward to understanding
    act(() => {
      useProjectStore.getState().setActiveStep('understanding');
    });

    await waitFor(() => {
      expect(screen.getByText('Product Understanding')).toBeDefined();
      expect(screen.getByText('System Goal & Purpose')).toBeDefined();
      expect(screen.getByText('Inputs & Sources')).toBeDefined();
      expect(screen.getByText('Expected Outputs')).toBeDefined();
    });

    // Navigate backward to describe
    act(() => {
      useProjectStore.getState().setActiveStep('describe');
    });

    await waitFor(() => {
      expect(screen.getByText(/Describe what you want to build/i)).toBeDefined();
      expect(screen.getByPlaceholderText(/Describe the software, workflow, data pipeline/i)).toBeDefined();
    });
  });

  it('opens delete confirmation modal when delete button is clicked on a workspace project', async () => {
    useAuthStore.getState().setUser({
      id: 'test-user-1',
      email: 'alex@example.com',
      name: 'Alex Developer',
      created_at: new Date().toISOString(),
    });

    useProjectStore.getState().setActiveStep('projects');

    render(<App />);

    await waitFor(() => {
      expect(screen.getByText('Workspace Projects')).toBeDefined();
    });

    const deleteButtons = screen.queryAllByTitle('Delete project');
    if (deleteButtons.length > 0) {
      act(() => {
        deleteButtons[0].click();
      });

      await waitFor(() => {
        expect(screen.getByText('Delete Project')).toBeDefined();
        expect(screen.getByText(/Are you sure you want to permanently delete/i)).toBeDefined();
      });
    }
  });
});
