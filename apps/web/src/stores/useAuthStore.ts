import { create } from 'zustand';
import { User, AuthResponse } from '../types';
import { API_BASE } from '../api/config';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  isCheckingAuth: boolean;
  authError: string | null;

  setToken: (token: string | null) => void;
  setUser: (user: User | null) => void;
  clearError: () => void;
  login: (email: string, password: string) => Promise<boolean>;
  register: (email: string, name: string, password: string) => Promise<boolean>;
  logout: () => Promise<void>;
  checkAuth: () => Promise<void>;
}

const getStoredToken = (): string | null => {
  if (typeof window === 'undefined') return null;
  try {
    return localStorage.getItem('ghostwriter_token');
  } catch {
    return null;
  }
};

const initialToken = getStoredToken();

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: initialToken,
  isLoading: false,
  isCheckingAuth: !!initialToken,
  authError: null,

  setToken: (token) => {
    if (typeof window !== 'undefined') {
      try {
        if (token) {
          localStorage.setItem('ghostwriter_token', token);
        } else {
          localStorage.removeItem('ghostwriter_token');
        }
      } catch {
        // LocalStorage access issues
      }
    }
    set({ token });
  },

  setUser: (user) => set({ user }),

  clearError: () => set({ authError: null }),

  login: async (email, password) => {
    set({ isLoading: true, authError: null });
    try {
      const res = await fetch(`${API_BASE}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Invalid email or password' }));
        throw new Error(err.detail || 'Login failed');
      }

      const data: AuthResponse = await res.json();
      get().setToken(data.access_token);
      set({ user: data.user, isLoading: false, isCheckingAuth: false, authError: null });
      return true;
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Login failed';
      set({ authError: msg, isLoading: false });
      return false;
    }
  },

  register: async (email, name, password) => {
    set({ isLoading: true, authError: null });
    try {
      const res = await fetch(`${API_BASE}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, name, password }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Registration failed' }));
        throw new Error(err.detail || 'Registration failed');
      }

      const data: AuthResponse = await res.json();
      get().setToken(data.access_token);
      set({ user: data.user, isLoading: false, isCheckingAuth: false, authError: null });
      return true;
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Registration failed';
      set({ authError: msg, isLoading: false });
      return false;
    }
  },

  logout: async () => {
    try {
      await fetch(`${API_BASE}/api/auth/logout`, { method: 'POST' });
    } catch {
      // ignore network errors on logout
    }
    get().setToken(null);
    set({ user: null, authError: null, isCheckingAuth: false });
  },

  checkAuth: async () => {
    const token = get().token;
    if (!token) {
      set({ isCheckingAuth: false });
      return;
    }
    // If user is already loaded in memory (e.g. from register or login), never trigger loading screen
    if (get().user) {
      set({ isCheckingAuth: false });
      return;
    }
    set({ isCheckingAuth: true });
    try {
      const res = await fetch(`${API_BASE}/api/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const user: User = await res.json();
        set({ user, isCheckingAuth: false });
      } else {
        // Token invalid or expired
        get().setToken(null);
        set({ user: null, isCheckingAuth: false });
      }
    } catch {
      // network error, retain offline tolerance or reset
      set({ isCheckingAuth: false });
    }
  },
}));

export const authHeaders = (): Record<string, string> => {
  const token = useAuthStore.getState().token;
  return token ? { Authorization: `Bearer ${token}` } : {};
};
