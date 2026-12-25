import { Component, ChangeDetectorRef, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Router } from '@angular/router';

interface LoginResponse {
  token: string;
  tokenType: string;
  userId: number;
  fullName: string;
  email: string;
  role: string;
  message: string;
}

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './login.html',
  styleUrl: './login.scss'
})
export class App {
  private readonly http = inject(HttpClient);
  private readonly cdr = inject(ChangeDetectorRef);
  private readonly router = inject(Router);

  private readonly loginApi =
    'http://localhost:8080/api/auth/login';

  email = '';
  password = '';
  rememberMe = false;
  showPassword = false;
  message = '';
  messageType: 'error' | 'info' = 'info';
  isSubmitting = false;

  onSubmit(): void {
    this.message = '';

    if (!this.email.trim() || !this.password) {
      this.showMessage(
        'Please enter your email address and password.',
        'error'
      );
      return;
    }

    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!emailPattern.test(this.email.trim())) {
      this.showMessage(
        'Please enter a valid email address.',
        'error'
      );
      return;
    }

    if (this.isSubmitting) {
      return;
    }

    this.isSubmitting = true;

    const loginData = {
      email: this.email.trim(),
      password: this.password
    };

    this.http.post<LoginResponse>(this.loginApi, loginData)
      .subscribe({
        next: (response) => {
          this.isSubmitting = false;
          this.cdr.detectChanges();

          if (!response?.token) {
            this.showMessage(
              'Login response is invalid. Please try again.',
              'error'
            );
            return;
          }

          const userData = {
            userId: response.userId,
            fullName: response.fullName,
            email: response.email,
            role: response.role
          };

          // Remove any previous login session
          localStorage.removeItem('voxdesk_token');
          localStorage.removeItem('voxdesk_user');
          sessionStorage.removeItem('voxdesk_token');
          sessionStorage.removeItem('voxdesk_user');

          // Remember me = persistent login
          const storage = this.rememberMe
            ? localStorage
            : sessionStorage;

          storage.setItem('voxdesk_token', response.token);
          storage.setItem(
            'voxdesk_user',
            JSON.stringify(userData)
          );

          this.password = '';

          this.showMessage(
            'Login successful! Welcome to VoxDesk, ' +
            response.fullName + '.',
            'info'
          );

          console.log('VoxDesk authentication successful.');
          console.log('Authenticated role:', response.role);

          if (String(response.role).toUpperCase() === 'ADMIN') {
            void this.router.navigateByUrl('/dashboard');
          } else {
            this.showMessage('Login successful. Administrator dashboard access is not available for this account.', 'info');
          }
        },

        error: (error: HttpErrorResponse) => {
          this.isSubmitting = false;
          this.cdr.detectChanges();

          if (error.status === 401 || error.status === 403) {
            this.showMessage(
              'Invalid email address or password.',
              'error'
            );
          } else if (error.status === 0) {
            this.showMessage(
              'Cannot connect to the server. Please make sure the VoxDesk backend is running.',
              'error'
            );
          } else {
            this.showMessage(
              error.error?.message ||
              'Login failed. Please try again later.',
              'error'
            );
          }

          console.error('Login API error:', error.status);
        }
      });
  }

  onForgotPassword(): void {
    this.showMessage(
      'Password recovery is not configured yet. Please contact your system administrator.',
      'info'
    );
  }

  private showMessage(
    message: string,
    type: 'error' | 'info'
  ): void {
    this.message = message;
    this.messageType = type;
    this.cdr.detectChanges();
  }
}
