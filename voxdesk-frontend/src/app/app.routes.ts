import { Routes, CanActivateFn, Router } from '@angular/router';
import { inject } from '@angular/core';
import { App as LoginComponent } from './login';
import { DashboardComponent } from './dashboard';
import { LiveCallsComponent } from './live-calls';

const adminGuard: CanActivateFn = () => {
  const router = inject(Router);
  const token = localStorage.getItem('voxdesk_token')
    || sessionStorage.getItem('voxdesk_token');

  const rawUser = localStorage.getItem('voxdesk_user')
    || sessionStorage.getItem('voxdesk_user');

  if (!token || !rawUser) {
    return router.parseUrl('/login');
  }

  try {
    const user = JSON.parse(rawUser);
    if (String(user.role).toUpperCase() === 'ADMIN') {
      return true;
    }
  } catch {
    // Invalid session data.
  }

  return router.parseUrl('/login');
};

export const routes: Routes = [
  // Default page: Live Calls UI preview
  { path: '', redirectTo: 'live-calls', pathMatch: 'full' },

  // Login page remains available
  { path: 'login', component: LoginComponent },

  { path: 'dashboard-preview', component: DashboardComponent },

  {
    path: 'dashboard',
    component: DashboardComponent,
    canActivate: [adminGuard]
  },

  // Live Calls frontend preview
  { path: 'live-calls', component: LiveCallsComponent },

  { path: '**', redirectTo: 'live-calls' }
];
