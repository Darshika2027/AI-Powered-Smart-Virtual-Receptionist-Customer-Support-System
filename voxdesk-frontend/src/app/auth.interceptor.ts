import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from './services/auth.service';

export const authInterceptor: HttpInterceptorFn = (request, next) => {
  const auth = inject(AuthService);
  const token = auth.getToken();

  const isBackendRequest =
    request.url.startsWith('http://localhost:8080/') ||
    request.url.startsWith('http://127.0.0.1:8080/');

  const isLoginRequest = request.url.includes('/api/auth/login');

  if (!token || !isBackendRequest || isLoginRequest) {
    return next(request);
  }

  return next(request.clone({
    setHeaders: {
      Authorization: `Bearer ${token}`
    }
  }));
};
