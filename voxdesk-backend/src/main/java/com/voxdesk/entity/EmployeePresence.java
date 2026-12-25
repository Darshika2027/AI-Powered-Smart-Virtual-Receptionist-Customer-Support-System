package com.voxdesk.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "employee_presence")
public class EmployeePresence {
    @Id
    public Long staffId;

    @Column(nullable = false)
    public String availability = "OFFLINE";

    public LocalDateTime updatedAt;

    @PrePersist
    @PreUpdate
    public void updateTime() {
        updatedAt = LocalDateTime.now();
    }
}
