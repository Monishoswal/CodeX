import React, { useEffect, useRef } from 'react';
import { useAuthStore } from '../stores/useAuthStore';
import { useProjectStore } from '../stores/useProjectStore';
import { StepId } from '../types';
import { SignInPage } from '../components/auth/SignInPage';
import { AuthLoadingScreen } from '../components/auth/AuthLoadingScreen';
import { AppShell } from '../components/layout/AppShell';

import { API_BASE } from '../api/config';

const STEP_ROUTES: Record<string, StepId> = {
  '/dashboard': 'projects',
  '/projects': 'projects',
  '/describe': 'describe',
  '/understanding': 'understanding',
  '/recommendations': 'recommendations',
  '/specification': 'specification',
  '/workflow': 'workflow',
  '/tests': 'tests',
  '/build': 'build',
};

const STEP_TO_ROUTE: Record<StepId, string> = {
  projects: '/dashboard',
  describe: '/describe',
  understanding: '/understanding',
  recommendations: '/recommendations',
  specification: '/specification',
  workflow: '/workflow',
  tests: '/tests',
  build: '/build',
};

export const AppRouter: React.FC = () => {
  const { user, isCheckingAuth, checkAuth } = useAuthStore();
  const { activeStep, setActiveStep, verifyServerSession } = useProjectStore();
  const hasInitializedRoute = useRef(false);

  // 1. Initial session verification & server instance verification on mount
  useEffect(() => {
    checkAuth();

    // Check backend server instance to detect if server was switched off/restarted
    fetch(`${API_BASE}/api/compiler/status`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.server_instance_id) {
          verifyServerSession(data.server_instance_id);
        }
      })
      .catch(() => {
        // Backend not reachable yet
      });
  }, [checkAuth, verifyServerSession]);


  // 2. Parse initial entry URL once when user auth is resolved
  useEffect(() => {
    if (isCheckingAuth || hasInitializedRoute.current) return;
    hasInitializedRoute.current = true;

    if (typeof window === 'undefined') return;
    const path = window.location.pathname.toLowerCase() || '/';

    if (!user) {
      if (path !== '/' && path !== '/login') {
        try {
          sessionStorage.setItem('codex_return_url', path);
        } catch {
          // ignore
        }
        window.history.replaceState(null, '', '/login');
      }
    } else {
      if (path === '/' || path === '/login') {
        let returnUrl: string | null = null;
        try {
          returnUrl = sessionStorage.getItem('codex_return_url');
          if (returnUrl) sessionStorage.removeItem('codex_return_url');
        } catch {
          returnUrl = null;
        }

        const target = returnUrl && STEP_ROUTES[returnUrl] ? returnUrl : '/dashboard';
        const targetStep = STEP_ROUTES[target] || 'projects';
        setActiveStep(targetStep);
        window.history.replaceState(null, '', target);
      } else if (STEP_ROUTES[path]) {
        setActiveStep(STEP_ROUTES[path]);
      }
    }
  }, [user, isCheckingAuth, setActiveStep]);

  // 3. Browser Back / Forward navigation (popstate)
  useEffect(() => {
    const handlePopState = () => {
      if (typeof window === 'undefined') return;
      const p = window.location.pathname.toLowerCase() || '/';
      const currentUser = useAuthStore.getState().user;
      if (currentUser && STEP_ROUTES[p]) {
        setActiveStep(STEP_ROUTES[p]);
      }
    };

    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, [setActiveStep]);

  // 4. One-way push to browser URL when activeStep changes inside the app
  useEffect(() => {
    if (!user || isCheckingAuth || typeof window === 'undefined') return;

    const expectedRoute = STEP_TO_ROUTE[activeStep] || '/dashboard';
    if (window.location.pathname.toLowerCase() !== expectedRoute) {
      window.history.pushState(null, '', expectedRoute);
    }
  }, [activeStep, user, isCheckingAuth]);

  // Loading Screen while verifying session
  if (isCheckingAuth) {
    return <AuthLoadingScreen />;
  }

  // Unauthenticated Screen
  if (!user) {
    return <SignInPage />;
  }

  // Authenticated App Shell
  return <AppShell />;
};
