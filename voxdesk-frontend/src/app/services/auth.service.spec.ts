import { describe, it, expect, beforeEach } from 'vitest';
import { AuthService } from './auth.service';

describe('VoxDesk AuthService', () => {
  let auth: AuthService;

  const user = {
    userId: 1,
    fullName: 'Test User',
    email: 'test@example.com',
    role: 'ADMIN'
  };

  function makeToken(exp: number): string {
    const payload = btoa(JSON.stringify({ exp }))
      .replace(/=/g, '')
      .replace(/\+/g, '-')
      .replace(/\//g, '_');

    return `header.${payload}.signature`;
  }

  beforeEach(() => {
    localStorage.clear();
    sessionStorage.clear();
    auth = new AuthService();
  });

  it('returns unauthenticated when no token exists', () => {
    expect(auth.isAuthenticated()).toBe(false);
  });

  it('accepts a valid session token and user', () => {
    sessionStorage.setItem('voxdesk_token', makeToken(Date.now() / 1000 + 3600));
    sessionStorage.setItem('voxdesk_user', JSON.stringify(user));

    expect(auth.isAuthenticated()).toBe(true);
  });

  it('recognises the ADMIN role', () => {
    localStorage.setItem('voxdesk_token', makeToken(Date.now() / 1000 + 3600));
    localStorage.setItem('voxdesk_user', JSON.stringify(user));

    expect(auth.hasRole('ADMIN')).toBe(true);
    expect(auth.hasRole('STAFF')).toBe(false);
  });

  it('rejects an expired token and clears the session', () => {
    sessionStorage.setItem('voxdesk_token', makeToken(Date.now() / 1000 - 60));
    sessionStorage.setItem('voxdesk_user', JSON.stringify(user));

    expect(auth.isAuthenticated()).toBe(false);
    expect(sessionStorage.getItem('voxdesk_token')).toBeNull();
    expect(sessionStorage.getItem('voxdesk_user')).toBeNull();
  });

  it('rejects a malformed token and clears the session', () => {
    localStorage.setItem('voxdesk_token', 'invalid-token');
    localStorage.setItem('voxdesk_user', JSON.stringify(user));

    expect(auth.isAuthenticated()).toBe(false);
    expect(localStorage.getItem('voxdesk_token')).toBeNull();
    expect(localStorage.getItem('voxdesk_user')).toBeNull();
  });

  it('clears both localStorage and sessionStorage on logout', () => {
    localStorage.setItem('voxdesk_token', 'local-token');
    localStorage.setItem('voxdesk_user', JSON.stringify(user));
    sessionStorage.setItem('voxdesk_token', 'session-token');
    sessionStorage.setItem('voxdesk_user', JSON.stringify(user));

    auth.logout();

    expect(localStorage.getItem('voxdesk_token')).toBeNull();
    expect(localStorage.getItem('voxdesk_user')).toBeNull();
    expect(sessionStorage.getItem('voxdesk_token')).toBeNull();
    expect(sessionStorage.getItem('voxdesk_user')).toBeNull();
    expect(auth.isAuthenticated()).toBe(false);
  });

  it('returns the correct dashboard route for ADMIN', () => {
    localStorage.setItem('voxdesk_token', makeToken(Date.now() / 1000 + 3600));
    localStorage.setItem('voxdesk_user', JSON.stringify(user));

    expect(auth.getDashboardRoute()).toBe('/admin');
  });

  it('returns the staff dashboard route for STAFF', () => {
    const staff = { ...user, role: 'STAFF' };
    localStorage.setItem('voxdesk_token', makeToken(Date.now() / 1000 + 3600));
    localStorage.setItem('voxdesk_user', JSON.stringify(staff));

    expect(auth.getDashboardRoute()).toBe('/dashboard');
  });
});