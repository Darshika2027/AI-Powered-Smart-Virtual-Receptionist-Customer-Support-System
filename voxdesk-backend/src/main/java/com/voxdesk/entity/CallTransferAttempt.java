package com.voxdesk.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "call_transfer_attempts")
public class CallTransferAttempt {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(nullable = false)
    public Long callId;

    public Long employeeId;
    public String result;
    public String notes;
    public LocalDateTime attemptTime;

    @PrePersist
    public void onCreate() {
        if (attemptTime == null) attemptTime = LocalDateTime.now();
    }
}
