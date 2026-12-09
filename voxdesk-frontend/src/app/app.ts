import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.scss'
})
export class App {
  title = 'VoxDesk';

  email = '';
  password = '';
  rememberMe = false;
  showPassword = false;

  emailError = '';
  passwordError = '';
  loginMessage = '';

  togglePassword(): void {
    this.showPassword = !this.showPassword;
  }

  validateForm(): boolean {
    this.emailError = '';
    this.passwordError = '';
    this.loginMessage = '';

    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!this.email.trim()) {
      this.emailError = 'Email address is required.';
    } else if (!emailPattern.test(this.email.trim())) {
      this.emailError = 'Please enter a valid email address.';
    }

    if (!this.password) {
      this.passwordError = 'Password is required.';
    } else if (this.password.length < 8) {
      this.passwordError = 'Password must contain at least 8 characters.';
    }

    return !this.emailError && !this.passwordError;
  }

  onSubmit(): void {
    if (!this.validateForm()) {
      return;
    }

    this.loginMessage =
      'Form validation successful. Authentication API integration is pending.';
  }

  forgotPassword(): void {
    this.loginMessage =
      'Password recovery will be available after backend integration.';
  }
}