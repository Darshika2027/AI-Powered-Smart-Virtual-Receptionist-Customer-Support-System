import { TestBed } from '@angular/core/testing';
import { describe, it, expect, beforeEach } from 'vitest';
import { App } from './app';

describe('VoxDesk App', () => {
  let fixture: any;
  let component: App;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App]
    }).compileComponents();

    fixture = TestBed.createComponent(App);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create the VoxDesk application', () => {
    expect(component).toBeTruthy();
  });

  it('should render the application root element', () => {
    expect(fixture.nativeElement).toBeTruthy();
    expect(fixture.nativeElement instanceof HTMLElement).toBe(true);
  });
});