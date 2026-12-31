import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink, RouterLinkActive, Router } from '@angular/router';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class DashboardComponent {

  sidebarOpen = true;
  notificationOpen = false;
  profileOpen = false;
  dateOpen = false;

  selectedDate = 'Last 7 Days';

  menuItems = [
    { label: 'Dashboard', icon: '⌂', route: '/dashboard' },
    { label: 'Live Calls', icon: '☎', route: '/live-calls' },
    { label: 'Call Records', icon: '☷', route: '/call-records' },
    { label: 'Employees', icon: '♙', route: '/employees' },
    { label: 'Products & Services', icon: '⬡', route: '/products-services' },
    { label: 'FAQs', icon: '?', route: '/faqs' },
    { label: 'AI Settings', icon: '⚙', route: '/ai-settings' },
    { label: 'Reports', icon: '▥', route: '/reports' },
    { label: 'Business Details', icon: '▤', route: '/business-details' },
    { label: 'Users & Roles', icon: '♟', route: '/users-roles' },
    { label: 'Settings', icon: '⚙', route: '/settings' }
  ];

  stats = [
    {
      title: 'Total Calls',
      value: '324',
      change: '+18%',
      icon: '☎',
      direction: 'up',
      theme: 'gold'
    },
    {
      title: 'AI-Handled Calls',
      value: '251',
      change: '+22%',
      icon: '▣',
      direction: 'up',
      theme: 'gold'
    },
    {
      title: 'Transferred Calls',
      value: '56',
      change: '+12%',
      icon: '⇄',
      direction: 'up',
      theme: 'gold'
    },
    {
      title: 'Missed Calls',
      value: '17',
      change: '-6%',
      icon: '☎',
      direction: 'down',
      theme: 'red'
    }
  ];

  recentCalls = [
    {
      time: '10:42 AM',
      caller: '+94 77 123 4567',
      type: 'AI',
      result: 'Answered',
      status: 'answered'
    },
    {
      time: '10:15 AM',
      caller: '+94 71 987 6543',
      type: 'Transfer',
      result: 'Connected',
      status: 'connected'
    },
    {
      time: '09:50 AM',
      caller: '+94 76 555 2211',
      type: 'AI',
      result: 'Answered',
      status: 'answered'
    },
    {
      time: '09:27 AM',
      caller: '+94 77 888 3344',
      type: 'Transfer',
      result: 'Connected',
      status: 'connected'
    }
  ];

  constructor(private router: Router) {}

  toggleSidebar(): void {
    this.sidebarOpen = !this.sidebarOpen;
  }

  toggleNotifications(): void {
    this.notificationOpen = !this.notificationOpen;
    this.profileOpen = false;
  }

  toggleProfile(): void {
    this.profileOpen = !this.profileOpen;
    this.notificationOpen = false;
  }

  toggleDate(): void {
    this.dateOpen = !this.dateOpen;
  }

  changeDate(value: string): void {
    this.selectedDate = value;
    this.dateOpen = false;
  }

  logout(): void {
    localStorage.removeItem('voxdesk_token');
    localStorage.removeItem('voxdesk_user');
    sessionStorage.removeItem('voxdesk_token');
    sessionStorage.removeItem('voxdesk_user');
    this.router.navigate(['/login']);
  }
}