import { Routes, CanActivateFn, Router } from '@angular/router';
import { inject } from '@angular/core';
import { App as LoginComponent } from './login';
import { DashboardComponent } from './dashboard';

const adminGuard: CanActivateFn = () => {
  const router = inject(Router);
  const token = localStorage.getItem('voxdesk_token')
    || sessionStorage.getItem('voxdesk_token');

  const rawUser = localStorage.getItem('voxdesk_user')
    || sessionStorage.getItem('voxdesk_user');

  if (!token || !rawUser) {
    return router.parseUrl('/');
  }

  try {
    const user = JSON.parse(rawUser);
    if (String(user.role).toUpperCase() === 'ADMIN') {
      return true;
    }
  } catch {
    // Invalid session data: deny access.
  }

  return router.parseUrl('/');
};

export const routes: Routes = [
  { path: 'dashboard-preview', component: DashboardComponent },

  { path: '', component: LoginComponent },
  {
    path: 'dashboard',
    component: DashboardComponent,
    canActivate: [adminGuard]
  },
  { path: '**', redirectTo: '' }
];
