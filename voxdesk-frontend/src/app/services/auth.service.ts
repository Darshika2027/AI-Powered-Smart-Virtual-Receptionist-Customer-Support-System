import { Injectable } from '@angular/core';

export interface VoxDeskUser {
  userId: number;
  fullName: string;
  email: string;
  role: string;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly tokenKey = 'voxdesk_token';
  private readonly userKey = 'voxdesk_user';

  getToken(): string | null {
    return localStorage.getItem(this.tokenKey)
      || sessionStorage.getItem(this.tokenKey);
  }

  getUser(): VoxDeskUser | null {
    try {
      const raw = localStorage.getItem(this.userKey)
        || sessionStorage.getItem(this.userKey);

      if (!raw) return null;

      const user = JSON.parse(raw) as VoxDeskUser;

      if (
        typeof user.userId !== 'number' ||
        !user.email ||
        !user.role ||
        !user.fullName
      ) {
        return null;
      }

      return user;
    } catch {
      return null;
    }
  }

  isAuthenticated(): boolean {
    const token = this.getToken();

    if (!token) return false;

    try {
      const parts = token.split('.');
      if (parts.length !== 3) {
        this.logout();
        return false;
      }

      const base64 = parts[1]
        .replace(/-/g, '+')
        .replace(/_/g, '/');

      const padded = base64.padEnd(
        Math.ceil(base64.length / 4) * 4,
        '='
      );

      const payload = JSON.parse(atob(padded));

      const valid =
        typeof payload.exp === 'number' &&
        payload.exp * 1000 > Date.now() &&
        !!this.getUser();

      if (!valid) {
        this.logout();
      }

      return valid;
    } catch {
      this.logout();
      return false;
    }
  }

  hasRole(role: string): boolean {
    return this.isAuthenticated()
      && this.getUser()?.role?.toUpperCase() === role.toUpperCase();
  }

  getDashboardRoute(): string {
    return this.hasRole('ADMIN') ? '/admin' : '/dashboard';
  }

  logout(): void {
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.userKey);
    sessionStorage.removeItem(this.tokenKey);
    sessionStorage.removeItem(this.userKey);
  }
}
