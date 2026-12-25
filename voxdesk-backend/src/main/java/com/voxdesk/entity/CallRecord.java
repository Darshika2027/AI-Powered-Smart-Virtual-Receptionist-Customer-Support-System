package com.voxdesk.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "call_records")
public class CallRecord {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(unique = true)
    public String providerCallId;

    public String callerNumber;
    public String customerName;

    @Column(nullable = false)
    public String status = "RINGING";

    public LocalDateTime startedAt;
    public LocalDateTime endedAt;
    public Long durationSeconds;

    public Boolean muted = false;
    public Boolean onHold = false;

    public Long assignedEmployeeId;
    public String summary;
    public String source = "SIMULATED";

    @PrePersist
    public void onCreate() {
        if (startedAt == null) startedAt = LocalDateTime.now();
        if (muted == null) muted = false;
        if (onHold == null) onHold = false;
        if (status == null) status = "RINGING";
    }
}
