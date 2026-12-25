import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-live-calls',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './live-calls.html',
  styleUrl: './live-calls.scss'
})
export class LiveCallsComponent {
  activeTab: 'transcript' | 'details' = 'transcript';

  isMuted = false;
  isOnHold = false;
  isTransferOpen = false;
  isNoteOpen = false;
  callEnded = false;

  selectedEmployee = 'Select employee';
  noteText = '';

  employees = [
    'Kasun Perera',
    'Nimal Fernando',
    'Amali Silva',
    'Tharindu Jayasinghe'
  ];

  toggleMute(): void {
    this.isMuted = !this.isMuted;
  }

  toggleHold(): void {
    this.isOnHold = !this.isOnHold;
  }

  toggleTransfer(): void {
    this.isTransferOpen = !this.isTransferOpen;
  }

  selectEmployee(name: string): void {
    this.selectedEmployee = name;
    this.isTransferOpen = false;
  }

  toggleNote(): void {
    this.isNoteOpen = !this.isNoteOpen;
  }

  saveNote(): void {
    if (!this.noteText.trim()) return;
    this.noteText = '';
    this.isNoteOpen = false;
  }

  endCall(): void {
    this.callEnded = true;
    this.isOnHold = false;
  }

  setTab(tab: 'transcript' | 'details'): void {
    this.activeTab = tab;
  }
}
