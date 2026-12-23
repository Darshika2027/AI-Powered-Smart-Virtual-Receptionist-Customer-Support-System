import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class DashboardComponent {
  period = 'Last 7 Days';
  activeNav = 'Dashboard';
  administrator = 'Administrator';

  constructor(private router: Router) {
    try {
      const raw = localStorage.getItem('voxdesk_user')
        || sessionStorage.getItem('voxdesk_user');

      if (raw) {
        const user = JSON.parse(raw);
        this.administrator = user.fullName || 'Administrator';
      }
    } catch {
      this.administrator = 'Administrator';
    }
  }

  selectNav(item: string): void {
    this.activeNav = item;
  }

  logout(): void {
    localStorage.removeItem('voxdesk_token');
    localStorage.removeItem('voxdesk_user');
    sessionStorage.removeItem('voxdesk_token');
    sessionStorage.removeItem('voxdesk_user');
    void this.router.navigateByUrl('/');
  }
}