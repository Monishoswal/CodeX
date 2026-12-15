import { afterEach, describe, expect, it } from 'vitest';
import { authHeaders, useAuthStore } from '../stores/useAuthStore';

describe('authenticated API requests', () => {
  afterEach(() => useAuthStore.getState().setToken(null));

  it('includes the signed-in bearer token without exposing a stale token after logout', () => {
    useAuthStore.getState().setToken('test-access-token');
    expect(authHeaders()).toEqual({ Authorization: 'Bearer test-access-token' });

    useAuthStore.getState().setToken(null);
    expect(authHeaders()).toEqual({});
  });
});
