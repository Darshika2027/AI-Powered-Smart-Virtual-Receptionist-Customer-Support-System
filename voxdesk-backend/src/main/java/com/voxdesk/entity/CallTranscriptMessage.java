package com.voxdesk.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "call_transcript_messages")
public class CallTranscriptMessage {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(nullable = false)
    public Long callId;

    @Column(nullable = false)
    public String speaker;

    @Column(nullable = false, length = 5000)
    public String messageText;

    public LocalDateTime timestamp;

    @PrePersist
    public void onCreate() {
        if (timestamp == null) timestamp = LocalDateTime.now();
    }
}
